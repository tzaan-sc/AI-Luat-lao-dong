# HƯỚNG DẪN CHI TIẾT PHASE 8: NÂNG TẦM TRÍ TUỆ TRUY XUẤT & SUY LUẬN PHÁP LÝ V2

> **Thời lượng dự kiến:** 1–2 tuần *(triển khai theo 4 chặng độc lập `P8.1` → `P8.4`)*  
> **Đối chiếu lộ trình:** `ROADMAP.md` (mục `PHASE 8`: `P8.1` → `P8.4`) & `huongdan-lotrinh/roadmap_nang_cap_v2.md`  
> **Yêu cầu hạ tầng:** Máy local Windows + `.env` có `LLM_API_KEY` Google AI Studio (`gemini-3.5-flash-lite` + `gemini-embedding-001`). **Không cần GPU rời!**

---

## 1. Mục tiêu cốt lõi của Phase 8

Kết thúc Phase 7, kho dữ liệu đã tăng lên **14 văn bản chính thống / 7.202 đơn vị / 19 sự kiện Ontology / 9.308 cạnh Neo4j**. Tuy nhiên, năng lực truy xuất & suy luận trên bản web local vẫn còn **4 nút thắt**:

| Nút thắt hiện tại | Giải pháp Phase 8 | Thành phần đầu ra |
|---|---|---|
| Bản web local chỉ chạy BM25 + Graph → yếu với câu hỏi diễn đạt đời thường (*"sếp ép viết đơn"*, *"đuổi khéo"*) | **P8.1:** Dựng chỉ mục Semantic Vector bằng `gemini-embedding-001` (`768-dim` MRL) trên toàn bộ `1.118` Điều của 14 văn bản + mở rộng Khoản/Điểm con + RRF với BM25 | `scripts/build_semantic_index_v2.py` + `src/ct_legalrag/retrieval/semantic_v2.py` |
| Hội thoại dài 5–6 lượt chỉ nối chuỗi 2 câu hỏi cuối → dễ trôi chủ thể/mốc ngày | **P8.2:** Contextual Query Rewriting viết lại câu hỏi nối tiếp thành truy vấn độc lập đầy đủ tình tiết & mốc thời gian | `src/ct_legalrag/reasoning/query_rewriter.py` |
| LLM tự nhẩm số ngày làm việc, trần làm thêm giờ, trợ cấp thôi việc/BHTN → dễ sai số học | **P8.3:** Bộ công cụ tính toán pháp lý tất định chạy bằng Python thuần, tự gắn kết quả tính chính xác vào ngữ cảnh suy luận & giao diện | `src/ct_legalrag/tools/calculator.py` + `tests/test_calculator.py` |
| Chỉ có 1 tốc độ/mô hình cố định; câu hỏi ngoài 19 sự kiện Ontology bị trống bảng Thẩm định | **P8.4:** Chế độ **Tiêu chuẩn (`fast`)** vs **Chuyên sâu (`deep`)** trên giao diện Composer + Dynamic On-the-Fly Decomposition cho mọi chủ đề mở | `schemas.py`, `service.py`, `verifier.py`, `App.tsx` |

---

## 2. Chi tiết 4 Chặng triển khai (`P8.1` → `P8.4`)

### Chặng 1 (`P8.1`): Hybrid Semantic Vector Search ngay trên Web Local
1. **Chiến lược tiết kiệm TPM & tối ưu RAM cho máy 16 GB:**
   - Gói Free Tier Google AI Studio cấp **`100 RPM | 30K TPM | 1K RPD`** cho `gemini-embedding-001`.
   - Thay vì embed toàn bộ `7.202` đơn vị (~1,1 triệu token), hệ thống embed **toàn bộ `1.118` Điều (Article)** kèm `context_header + tiêu đề + trích yếu` (~110K token, dựng 1 lần duy nhất mất ~3–4 phút, kiểm soát tốc độ tự động tránh 429 TPM) ở chuẩn **`768-dim` chuẩn hóa L2** → lưu gọn vào `data/processed/gemini_articles_v2.npz` (~3.4 MB) và nạp vào Qdrant (`vn_labor_law_v2_gemini`) nếu Docker Qdrant đang bật.
   - Khi người dùng hỏi: gọi 1 request `gemini-embedding-001` (~`0.2s`, `0 MB` RAM) → lọc hiệu lực theo `event_date` → tìm Top-10 Điều gần nghĩa nhất → mở rộng sang các Khoản/Điểm con phù hợp → hòa trộn RRF với BM25 7.202 đơn vị & Legal Graph.
2. **Lệnh dựng chỉ mục:**
   ```powershell
   uv run python scripts/build_semantic_index_v2.py
   ```

### Chặng 2 (`P8.2`): Contextual Query Rewriting cho Hội thoại Nhiều lượt
- Module `src/ct_legalrag/reasoning/query_rewriter.py`:
  - Nếu là lượt đầu tiên (`conversation_history` rỗng) → giữ nguyên `req.query` (0 độ trễ phát sinh).
  - Nếu là lượt hỏi nối tiếp (có đại từ *"vậy"*, *"trường hợp trên"*, *"công ty đó"*, *"còn nếu..."* hoặc câu bổ sung tình tiết ngắn):
    - Khi LLM trực tuyến: gọi viết lại siêu nhanh (`max_tokens=220`, `temperature=0.0`) để hợp nhất chủ thể, loại HĐLĐ, ngày sự việc và tình tiết mới nhất thành 1 câu hỏi độc lập rõ nghĩa.
    - Khi Offline: fallback ghép ngữ cảnh thông minh có giữ nguyên mốc ngày & từ khóa cốt lõi từ lượt trước.

### Chặng 3 (`P8.3`): Bộ Công cụ Tính toán Pháp lý Tất định (`LegalCalculatorTool`)
- Module `src/ct_legalrag/tools/calculator.py` cung cấp **5 hàm tính chuẩn luật + bộ tự động kích hoạt `auto_compute_legal_metrics(query, event_date)`**:
  1. `check_overtime_limits(...)` — Đối chiếu trần 50%/ngày, 40 giờ/tháng, 200–300 giờ/năm (Điều 107 BLLĐ & Điều 60 NĐ 145/2020).
  2. `calc_overtime_pay(...)` — Tính tiền lương làm thêm 150% / 200% / 300% + phụ cấp làm đêm (+30% và +20% Điều 98 BLLĐ).
  3. `calc_notice_deadline(...)` — Tính ngày cuối cùng hết hạn báo trước (hỗ trợ cả **ngày lịch** 45/30/120 ngày lẫn **ngày làm việc** 3/5 ngày loại trừ T7/CN và ngày lễ quốc gia Việt Nam Điều 112).
  4. `calc_severance_or_job_loss(...)` — Tính trợ cấp thôi việc (Điều 46: 0,5 tháng/năm) & trợ cấp mất việc làm (Điều 47: 1 tháng/năm, tối thiểu 2 tháng) áp dụng đúng quy tắc làm tròn lẻ tháng tại Điều 8 NĐ 145/2020 (`1–6 tháng → 0,5 năm`, `> 6 tháng → 1 năm`).
  5. `calc_unemployment_benefit(...)` — Tính mức hưởng (60% lương BQ 6 tháng), trần tối đa (5 lần lương tối thiểu vùng theo đúng mốc `NĐ 74/2024` vs `NĐ 293/2025`), số tháng hưởng (`3–12 tháng`) và ngày bắt đầu hưởng (**ngày thứ 16** theo Luật 38/2013 vs **ngày làm việc thứ 11** theo Luật 74/2025).
- Mọi kết quả tính được chèn thành khối **`KẾT QUẢ TÍNH TOÁN PHÁP LÝ ĐÃ KIỂM CHỨNG`** vào prompt để LLM trích dẫn chính xác tuyệt đối, đồng thời trả về trong `QueryResponse.calculations` để hiển thị trực quan trên giao diện.

### Chặng 4 (`P8.4`): Chế độ Nhanh vs Chuyên sâu & Dynamic Decomposition
- Thêm tham số `reasoning_mode: "fast" | "deep"` vào `QueryRequest`:
  - **`fast` (Tiêu chuẩn — mặc định):** `gemini-3.5-flash-lite` (500 câu/ngày, ~3–4s) → fallback `gemini-3.1-flash-lite` → `gemma-4-31b-it`.
  - **`deep` (Chuyên sâu):** ưu tiên `gemini-3.8-flash` → fallback `gemini-4-hydrogen` → `gemini-3.6-flash` → `gemini-3.5-flash-lite` cho các tình huống cực khó nhiều tầng.
- Khi câu hỏi nằm ngoài 19 sự kiện Ontology (`legal_events == []`), prompt bật chế độ **Dynamic Legal Decomposition** yêu cầu LLM tự sinh 2–3 mục `checked_conditions` bám sát bằng chứng truy xuất để bảng **Hồ sơ Thẩm định** bên phải luôn có đầy đủ checklist kiểm chứng.

---

## 3. Gate 8 — Checklist nghiệm thu trước khi sang Phase 9

- [ ] Chỉ mục Semantic `data/processed/gemini_articles_v2.npz` phủ đủ `1.118` Điều của 14 văn bản, truy vấn đời thường (*"sếp ép viết đơn nghỉ việc"*, *"trừ lương đi muộn"*) lọt Top-3 điều luật đúng.
- [ ] `tests/test_calculator.py` pass 100% (20+ ca biên số học, ngày làm việc, làm tròn lẻ tháng, chuyển giao 2025/2026).
- [ ] Hội thoại đa lượt 3–5 câu giữ nguyên chủ thể & mốc thời gian nhờ Contextual Query Rewriting.
- [ ] Giao diện Composer có bộ chọn **`Tiêu chuẩn`** / **`Chuyên sâu`** và hiển thị thẻ kết quả tính toán pháp lý trực quan khi phát sinh số liệu.
- [ ] Toàn bộ `uv run pytest -q` và `frontend npm run build` xanh 100%, chia commit sạch trước khi push.
