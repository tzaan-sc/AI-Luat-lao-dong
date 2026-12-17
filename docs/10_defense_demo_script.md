# KỊCH BẢN DEMO BẢO VỆ & DÀN Ý SLIDE THUYẾT TRÌNH (PHASE 6 — P6.4)

---

## Phần 1: Dàn ý 12 Slide Bảo vệ Đề tài (~12–15 phút)

1. **Slide 1 — Trang bìa:** *CT-LegalRAG: Hệ thống Hỏi đáp Pháp luật Lao động Việt Nam Có Nhận Thức Điều Kiện, Ngoại Lệ và Hiệu Lực Thời Gian*.
2. **Slide 2 — Bài toán thực tế & Động lực:** Ví dụ thực tế chấm dứt HĐLĐ (1 câu hỏi cần kiểm tra đồng thời căn cứ Điều 36 + báo trước + ngoại lệ Điều 37 + hiệu lực 2026).
3. **Slide 3 — Khoảng trống Nghiên cứu (Research Gap):** Tổng hợp 38 bài báo (NLLP 2026, ACL 2026 LegalGraphRAG, DS Journals 2026) → Bảng so sánh chứng minh truy xuất đúng luật CHƯA ĐỦ.
4. **Slide 4 — Corpus Pháp luật 2026 & Đồ thị Thời gian (Neo4j):** 7 văn bản chính thức (944 Điều → 3,976 `:LegalUnit`, 4,914 cạnh, 0 cạnh treo; 4 sửa đổi BLLĐ 2026 + Luật 74/2025 + NĐ 337/2025).
5. **Slide 5 — Bộ Benchmark `VN-LaborTermination-CTBench-2026` (C4):** 200 câu (50 dev / 150 test), 6 nhóm, 18 câu thiếu dữ kiện, 100% kiểm chứng trích dẫn gốc.
6. **Slide 6 — Kiến trúc Đề xuất CT-LegalRAG (5 Modules):** Sơ đồ luồng dữ liệu + 3 đóng góp kỹ thuật **C1** (Graph-guided Decomposition), **C2** (Hybrid Temporal Graph Retrieval), **C3** (Verifier + Consistency Guard + Citation Post-Check).
7. **Slide 7 — Thiết kế Thực nghiệm Công bằng:** Cùng `Qwen3-4B` (`temp=0, seed=42`), cùng `BGE-M3` + `BGE-Reranker-v2-m3`, 5 hệ thống `M1–M5`, 6 biến thể Ablation, 9 chỉ số, Paired Bootstrap (`n=10,000`), 15 runs trên MLflow.
8. **Slide 8 — Kết quả Chính (Main Table — Hình 1):** M5 dẫn đầu **8/9 chỉ số** (`R@5 76.7% ***`, `Temp 99.4%`, `Halluc 0.0%`, `Cond 94.6% ***`, `Exc 90.3%`, `Ans 64.0% test / 71.0% dev`).
9. **Slide 9 — Nghiên cứu Cắt bỏ (Ablation Study — Hình 2):** Chứng minh C3 (`-9.7% Ans / -14.9% Exc`), C1 (`-6.0% Ans / -7.8% Exc`), C2 Temporal (`-12.8% Temp / -8.0% R@5`).
10. **Slide 10 — Phân tích theo 6 nhóm câu hỏi & Vai trò (Hình 3) + Thảo luận Hạn chế:** Điểm mạnh trên `Q1/Q5/Q6`, `employee`/`employer`/`both`, và phân tích trung thực giới hạn LLM 4B trên `Q2` & `Underspecified`.
11. **Slide 11 — Demo Trực tiếp Hệ thống (3 Kịch bản 1-click trên Web UI):** Chuyển sang trình duyệt http://localhost:5173.
12. **Slide 12 — Kết luận & Hướng phát triển:** LoRA Verifier chuyên dụng, mở rộng toàn bộ BLLĐ, Human Evaluation mở rộng cùng chuyên gia luật.

---

## Phần 2: Kịch bản Chạy Demo Trực tiếp 3 Tình huống (5 phút)

### Chuẩn bị trước buổi bảo vệ (2 lệnh)
```powershell
# Terminal 1 (Backend FastAPI)
uv run uvicorn ct_legalrag.api.main:app --port 8000

# Terminal 2 (Frontend React + TS)
cd frontend; npm run dev
```
*(Nếu không bật Kaggle GPU lúc bảo vệ, hệ thống tự chạy ở **`offline_verified_demo`** cực nhanh < 0.2s, vẫn truy xuất thật 3,976 điều khoản & kiểm chứng đầy đủ Ma trận Điều kiện/Ngoại lệ!)*

### 3 Kịch bản trình diễn (bấm trực tiếp 3 nút 1-click trên giao diện)
1. **Kịch bản 1 — Bắt trúng ngoại lệ bảo vệ ẩn (`DEMO_01_HIDDEN_EXCEPTION`):**
   - *Tình huống:* Công ty báo trước đủ 30 ngày cho HĐ 24 tháng vì không đạt KPI, nhưng anh Quân đang nuôi con 08 tháng tuổi (`2026-05-10`).
   - *Điểm nhấn trình bày:* Bật nút **"So sánh M1 Naive RAG"** → M1 chỉ dẫn chung chung hoặc bỏ qua Điều 37; **CT-LegalRAG** đánh dấu đỏ ngay thẻ `E_MATERNITY_AND_CHILD_UNDER_12M (Vi phạm ngoại lệ cấm)` và kết luận **TRÁI PHÁP LUẬT**. Bấm vào thẻ `45-2019-QH14:v2021:Art37:Cl3` để mở Drawer xem nguyên văn & lịch sử thay thế từ `10-2012-QH13:v2013:Art39`.
2. **Kịch bản 2 — Nhận thức hiệu lực theo thời gian (`DEMO_02_TEMPORAL_COMPARE`):**
   - *Tình huống:* So sánh điều kiện loại trừ hưởng BHTN & thời điểm hưởng giữa tháng 10/2025 (`Luật 38/2013`) và tháng 08/2026 (`Luật 74/2025`).
   - *Điểm nhấn trình bày:* Chỉ cho hội đồng thấy 2 chip mốc hiệu lực (`2026-08-15` vs `2025-10-15`), nhãn hiệu lực trên từng thẻ căn cứ và dấu vết đồ thị `74-2025:Art38 —[REPLACES]→ 38-2013:Art49`.
3. **Kịch bản 3 — Chống đoán liều trên câu hỏi thiếu dữ kiện (`DEMO_03_UNDERSPECIFIED`):**
   - *Tình huống:* *"Hôm qua công ty gửi thông báo báo trước 15 ngày rồi cho tôi nghỉ việc. Công ty làm như vậy là đúng hay sai luật?"*
   - *Điểm nhấn trình bày:* Hệ thống **KHÔNG kết luận bừa**, chuyển sang banner vàng **CHƯA ĐỦ DỮ KIỆN — CẦN BỔ SUNG THÔNG TIN** kèm hộp danh sách câu hỏi làm rõ (loại HĐLĐ, căn cứ Điều 36, tình trạng bảo vệ Điều 37).

---

## Phần 3: Gợi ý Trả lời Câu hỏi Phản biện Thường Gặp
- **Hỏi: Vì sao chọn `Qwen3-4B` mà không dùng GPT-4o / Gemini?**
  - *Trả lời:* Để nghiên cứu tập trung chứng minh **giá trị của kiến trúc truy xuất & kiểm chứng (C1+C2+C3)** trong điều kiện tài nguyên hạn chế (tự vận hành trên 1–2 GPU T4 miễn phí, đảm bảo bảo mật dữ liệu pháp lý nội bộ và tái lập 100% với `temp=0, seed=42`).
- **Hỏi: Tại sao `Faithfulness` của M5 (80.5%) thấp hơn nhẹ so với M4 (83.7%)?**
  - *Trả lời:* Rất trung thực: do M5 xuất ma trận chi tiết từng điều kiện & ngoại lệ nên câu trả lời dài hơn (~700 token), một số ca chạm trần `max_tokens=850` phải dựng văn bản tóm lược từ ma trận thay vì trích nguyên văn dài — đây là đánh đổi đã phân tích rõ ở Mục 6 và có hướng khắc phục trực tiếp ở bản tiếp theo.
- **Hỏi: Làm sao đảm bảo không rò rỉ dữ liệu (`test.jsonl`) khi tinh chỉnh?**
  - *Trả lời:* Toàn bộ phân tích lỗi `P3.7` và tinh chỉnh `P4.6` chỉ chạy trên `dev.jsonl` (50 câu); `test.jsonl` (150 câu) được đóng băng mã nguồn trong `configs/experiment.yaml` trước khi chạy đánh giá Phase 5 và log toàn bộ 15 runs lên MLflow.
- **Hỏi: Vì sao phải viết parser cắt phân cấp Điều → Khoản → Điểm mà không dùng Fixed-size Chunking hay cắt theo Điều?**
  - *Trả lời:* Chúng em đã chạy thực nghiệm đối chứng trực tiếp 4 chiến lược trên Kaggle GPU (`experiments/results/chunking_eval_table.csv`, Hình 4): Fixed-512/1024 có `Boundary Integrity = 0.0%` và `Exact Clause/Point R@5 = 0.0%` (không thể gắn cạnh sửa đổi cấp Khoản như Khoản 1 Điều 139); cắt theo Điều làm phình ngữ cảnh Top-5 lên `10,105` ký tự (gấp 1.82×) và `Exact R@5` chỉ `3.9%`; trong khi Hierarchical Điều–Khoản–Điểm bảo toàn `100%` biên luật, giảm `45.2%` độ dài ngữ cảnh (`5,540` ký tự) và đạt **`Exact Clause/Point R@5 = 74.7%` (`p < 0.0001`)**.
