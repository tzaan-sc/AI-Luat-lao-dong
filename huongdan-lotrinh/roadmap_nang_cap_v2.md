# ROADMAP NÂNG CẤP & CẢI THIỆN DỰ ÁN — PHIÊN BẢN 2.0 (PHASES 7–10)

> **Mục tiêu tổng thể:** Nâng cấp **CT-LegalRAG / LaoĐộngAI** từ một hệ thống nghiên cứu đã hoàn thành trọn vẹn Phases 0–6 (37+ tests pass, 15 MLflow runs, báo cáo khoa học + giao diện web thực tế chạy `Gemini 3.5 Flash Lite`) thành **một nền tảng LegalTech Luật Lao động Việt Nam sắc bén, đáng tin cậy, mở rộng đa chủ đề và sẵn sàng vận hành thực tế**, đồng thời **bảo toàn 100% tính toàn vẹn khoa học của tập `test.jsonl` (N=150) đã công bố ở Phase 5**.

---

## 1. Bức tranh lộ trình & Ma trận Ưu tiên

```mermaid
flowchart LR
    P7["PHASE 7 (1 tuần)<br/>Làm sạch OCR, đồng bộ Neo4j<br/>& Mở rộng Corpus 2026"]
    P8["PHASE 8 (1–2 tuần)<br/>Semantic Search local,<br/>Query Rewrite & Legal Calculator"]
    P9["PHASE 9 (2 tuần)<br/>Upload HĐLĐ PDF/DOCX,<br/>SSE Streaming, DB & PII Shield"]
    P10["PHASE 10 (1–2 tuần)<br/>Human Eval, OOD Benchmark,<br/>Watcher & CI/CD Deploy"]

    P7 --> P8 --> P9 --> P10
```

| Ưu tiên | Phase | Hạng mục tác động cao nhất | Giải quyết hạn chế nào? | Chỉ tiêu đầu ra (KPI) |
|---|---|---|---|---|
| **P0 — Làm ngay** | Phase 7 | Sửa lỗi OCR `legal_units.jsonl` + đồng bộ Neo4j 13 sự kiện | Lỗi dấu PDF NĐ 145 (`tô chức`, `đông ý`) & lệch YAML ↔ Neo4j | `0` lỗi OCR trên nhóm điều luật lõi; Neo4j khớp 100% YAML |
| **P0 — Làm ngay** | Phase 8 | Bật Semantic Vector Search trên web local (`gemini-embedding-001` / Qdrant) | Web local hiện chỉ dùng BM25 nên yếu với câu hỏi đời thường | Recall@5 câu đời thường (OOD) đạt `≥ 82%` |
| **P1 — Quan trọng** | Phase 8 | `LegalCalculatorTool` + Contextual Query Rewriting | LLM tự nhẩm dễ sai số ngày/tiền; hội thoại dài 5–6 lượt dễ trôi ngữ cảnh | `100%` độ chính xác số học & đếm ngày làm việc |
| **P1 — Nổi bật** | Phase 9 | Upload & thẩm định Hợp đồng / Quyết định (PDF/DOCX) + Streaming SSE | Người dùng thực tế cần phân tích giấy tờ thật; trải nghiệm chờ JSON 4–5s | Time-to-First-Token `< 1.2s`; đọc sạch PDF/DOCX tiếng Việt |
| **P1 — Bền vững** | Phase 9 | SQLite/PostgreSQL lưu lịch sử + Feedback + PII Anonymizer | Lịch sử đang ở `localStorage`; dữ liệu nhạy cảm chưa ẩn danh trước khi gửi cloud | Lưu 100% phiên & `👍/👎` ở server; ẩn danh tự động CCCD/SĐT |
| **P2 — Học thuật** | Phase 10 | Hoàn tất Human Evaluation mù (P5.4) + OOD-50 + CI/CD | Thiếu điểm Cohen's Kappa từ chuyên gia luật; thiếu E2E & CI | Cohen's Kappa `≥ 0.75`; GitHub Actions xanh 100% |

> [!IMPORTANT]
> **Nguyên tắc chống rò rỉ dữ liệu nghiên cứu (Research Integrity Guardrail):**
> - Giữ nguyên bất biến bộ `data/benchmark/test.jsonl` (150 câu) và kết quả bảng M1–M5 trong `experiments/results/` làm mốc nghiên cứu chuẩn Phase 5.
> - Mọi văn bản mới (Luật BHXH 2024, NĐ 12/2022...) và bộ kiểm thử mới (`OOD-50`) được gắn tag **V2 / Production Extension** tách bạch rõ ràng với bảng kết quả luận văn Phase 5.

---

## PHASE 7: Làm sạch Dữ liệu gốc, Đồng bộ Đồ thị & Mở rộng Corpus (1 tuần — Ưu tiên P0)

### Mục tiêu
Loại bỏ nhiễu OCR trong kho văn bản hiện có, đồng bộ đồ thị Neo4j với Ontology 13 sự kiện và bổ sung các văn bản pháp luật giao thoa thường gặp nhất trong thực tế lao động.

### Các bước chi tiết
- [x] **P7.1 — Kiểm định & làm sạch lỗi OCR trên `data/processed/legal_units.jsonl`** *(Hoàn thành: `scripts/clean_ocr_units.py`, `docs/data_ocr_cleanup_log.md`, BM25 đã rebuild)*
  - Viết script `scripts/audit_ocr_quality.py` quét các từ sai dấu / ký tự rác do trích PDF (như `"tô chức"`, `"đông ý"`, `"Í."`, `"ˆ-."` trong NĐ 145/2020) và đối chiếu nguyên văn từ `vbpl.moj.gov.vn` / `congbao.chinhphu.vn`.
  - Sửa sạch văn bản nhưng **giữ nguyên 100% `unit_id`** để không làm gãy bất kỳ tham chiếu benchmark hay đồ thị nào.
  - Tái tạo `data/indexes/bm25_index.pkl` và chạy lại `uv run pytest -q`.
  - *Deliverable:* Báo cáo `docs/data_ocr_cleanup_log.md` + `legal_units.jsonl` & `bm25_index.pkl` sạch lỗi.

- [x] **P7.2 — Đồng bộ hóa Đồ thị Neo4j & `legal_ontology_nodes.jsonl` lên đầy đủ 13+ sự kiện** *(Hoàn thành: `4.041` nút / `5.000` cạnh, pass 100% `tests/test_graph.py`)*
  - Chạy lại pipeline sinh node/edge từ `data/processed/legal_ontology_seed.yaml` mới (đã tách `Art122:Cl4` / `Art137:Cl3` khỏi `Art37`, tách `Art70:Cl2 NĐ 145` khỏi `Art122:Cl1`, thêm `overtime_work`, `probation_contract`, `wage_and_salary_payment`, `annual_leave`).
  - Nạp đồng bộ lại vào Neo4j Docker (`scripts/build_graph.py`) và xác minh `tests/test_graph.py` xanh 100%.
  - *Deliverable:* Neo4j, `legal_ontology_nodes.jsonl`, `legal_relations.jsonl` và `legal_ontology_seed.yaml` đồng nhất tuyệt đối.

- [x] **P7.3 — Mở rộng Corpus v2 với 4 văn bản thực tiễn trọng yếu** *(Vượt chỉ tiêu: đã nạp **7 văn bản chính thống mới** — `41/2024/QH15`, `12/2022/NĐ-CP`, `74/2024/NĐ-CP`, `293/2025/NĐ-CP`, `84/2015/QH13`, `50/2024/QH15`, `158/2025/NĐ-CP` → tổng **14 văn bản / `7.202` đơn vị**, hợp lệ schema 100%)*
  - Thu thập nguyên văn chính thức và phân tầng bằng bộ chunker phân cấp (`C4_hierarchical_ct`):
    1. **Luật Bảo hiểm xã hội 41/2024/QH15** (hiệu lực 01/07/2025 — chế độ thai sản, ốm đau, BHXH một lần, lương hưu).
    2. **Nghị định 12/2022/NĐ-CP** (xử phạt vi phạm hành chính về lao động — mức phạt khi ép làm thêm giờ trái luật, chậm trả lương, sa thải sai quy trình).
    3. **Nghị định quy định mức lương tối thiểu vùng hiện hành** (phục vụ tính trần BHTN & kiểm tra vi phạm lương).
    4. **Thông tư 10/2020/TT-BLĐTBXH** (hướng dẫn chi tiết nội dung HĐLĐ, hội đồng trọng tài lao động).
  - *Deliverable:* Corpus v2 (`~5.500–6.500` `:LegalUnit`) có đầy đủ `effective_from` / `effective_to` và cạnh `GUIDES` / `REFERENCES`.

- [x] **P7.4 — Mở rộng Ontology sang các tranh chấp lao động phổ biến khác** *(Hoàn thành: **19 sự kiện / 41 điều kiện / 16 ngoại lệ**, nạp đồng bộ Neo4j `7.292` nút / `9.308` cạnh, 0 cạnh mồ côi)*
  - Bổ sung 4–5 `:LegalEvent` mới vào `legal_ontology_seed.yaml` & `query_understanding.py`:
    - `labor_discipline_other` (khiển trách, kéo dài thời hạn nâng lương, cách chức — Điều 124).
    - `workplace_accident_disease` (tai nạn lao động, bệnh nghề nghiệp).
    - `labor_dispute_resolution` (hòa giải viên lao động, thời hiệu khởi kiện — Điều 187–190).
    - `administrative_sanctions` (mức xử phạt hành chính theo NĐ 12/2022 khi DN vi phạm).
  - *Deliverable:* Ontology đạt `17+` sự kiện, bao phủ >85% câu hỏi thực tế của người lao động & HR.

---

## PHASE 8: Nâng tầm Trí tuệ Truy xuất & Suy luận Pháp lý (1–2 tuần — Ưu tiên P0–P1)

### Mục tiêu
Xóa khoảng cách giữa bản thực nghiệm Kaggle và bản Web thực tế; giúp hệ thống hiểu tốt ngôn ngữ đời thường, trò chuyện sâu nhiều lượt và tính toán số học chính xác 100%.

### Các bước chi tiết
- [x] **P8.1 — Bật Hybrid Semantic Vector Search ngay trên Web Local** *(Hoàn thành: `gemini-embedding-2`, `876` Điều hiện hành 2013–2026 × `768-dim` trong `gemini_articles_v2.npz`, kiểm chứng Top-1/Top-3 câu hỏi đời thường + lọc hiệu lực `v2026-07`)*
  - Xây dựng index vector thứ hai nhẹ/nhanh dùng **`gemini-embedding-2`** (có sẵn `100 RPM / 1K RPD` trên Google AI Studio Free Tier, không tốn GPU máy local) hoặc nối trực tiếp Qdrant local + model embedding ONNX nhẹ.
  - Kết nối `GeminiSemanticIndex` (`dense_search`) vào `CTTemporalGraphRetriever` trong `src/ct_legalrag/api/service.py` để chạy thật **Dense + BM25 + RRF + Temporal Filter + Legal Graph** trên web.
  - *Deliverable:* Truy vấn đời thường (*"sếp ép viết đơn nghỉ"*, *"bị phạt tiền trừ lương vì đi làm muộn"*, *"nghỉ thai sản con thứ hai 2026"*) lọt Top-1 đến Top-3 điều luật đúng.

- [x] **P8.2 — Contextual Query Rewriting cho Hội thoại Đa lượt** *(Hoàn thành: `src/ct_legalrag/reasoning/query_rewriter.py` + unit/API tests)*
  - Nâng cấp `_compose_effective_query()` trong `src/ct_legalrag/api/service.py`: khi `conversation_history` không rỗng, chạy bước tóm tắt/viết lại thành **1 câu truy vấn độc lập có đủ chủ thể, loại HĐ, mốc thời gian và tình tiết tích lũy** (chỉ gọi LLM khi lượt > 1 và có đại từ thay thế / bổ sung ngắn).
  - Bổ sung cơ chế giữ/cập nhật `event_date` thông minh khi người dùng đổi mốc so sánh giữa phiên.
  - *Deliverable:* Hội thoại nối tiếp giữ nguyên ngữ cảnh lượt trước và không gộp ép khi đổi chủ đề mới.

- [x] **P8.3 — Xây dựng Bộ Công cụ Tính toán Pháp lý Tất định (`src/ct_legalrag/tools/calculator.py`)** *(Hoàn thành: `15/15` unit test biên pass + tự động hiển thị thẻ tính toán kiểm chứng trên UI)*
  - Tách các phép tính dễ sai khỏi LLM sang module Python thuần có unit test 100%:
    - `check_overtime_limits(hours_per_day, work_days_per_month, normal_hours=8)`: kiểm tra vi phạm 50%/ngày, 40h/tháng, 200–300h/năm.
    - `calc_overtime_pay(hourly_wage, hours, day_type, is_night)`: tính chính xác 150% / 200% / 300% + phụ cấp ban đêm Điều 98.
    - `calc_notice_deadline(start_date, required_days, working_days_only)`: tính đúng ngày hết hạn báo trước (loại trừ cuối tuần/lễ khi tính *ngày làm việc*).
    - `calc_severance_and_job_loss(avg_salary_6m, worked_months, bhtn_months, reason)`: tính trợ cấp thôi việc (Điều 46) & mất việc làm (Điều 47, làm tròn lẻ tháng theo NĐ 145 Điều 8).
    - `calc_unemployment_benefit(avg_salary_6m, bhtn_months, region_min_wage, event_date)`: tính mức hưởng & thời điểm hưởng đúng theo mốc Luật 38/2013 vs Luật 74/2025.
  - Đưa kết quả tính toán đã kiểm chứng vào ngữ cảnh prompt để LLM giải thích dựa trên con số chính xác tuyệt đối.
  - *Deliverable:* `src/ct_legalrag/tools/calculator.py` + `tests/test_calculator.py` (`15/15` ca biên pass).

- [x] **P8.4 — Chế độ Suy luận Linh hoạt (Nhanh vs Chuyên sâu) & Dynamic Decomposition** *(Hoàn thành: nút chọn `Tiêu chuẩn` / `Chuyên sâu` trên Composer, Rule #8 Dynamic Decomposition, `60/60` pytest + Frontend build `0` lỗi)*
  - Thêm chọn chế độ trên Composer UI:
    - **Tiêu chuẩn (`fast`):** `gemini-3.5-flash-lite` (500/ngày, ~3–4s).
    - **Chuyên sâu (`deep`):** `gemini-3.8-flash` / `gemini-4-hydrogen` (dành cho ca đa điều khoản khó, cảnh báo rõ quota tiết kiệm).
  - Khi câu hỏi rơi vào chủ đề chưa có trong Ontology (`legal_events == []`), bật **Dynamic On-the-Fly Decomposition** (cho LLM tự sinh 2–3 điều kiện pháp lý cần kiểm tra từ top bằng chứng truy xuất) để bảng **Hồ sơ Thẩm định** bên phải luôn đầy đủ giá trị!
  - *Deliverable:* Mọi câu hỏi mở đều có bảng Thẩm định trực quan và kết luận chuẩn IRAC.

---

## PHASE 9: Nâng cấp Nền tảng Web thành Sản phẩm LegalTech Thực thụ (2 tuần — Ưu tiên P1)

### Mục tiêu
Biến **LaoĐộngAI** thành một ứng dụng web tương tác thực sự tiện dụng cho cả người lao động, nhân sự (HR) và sinh viên Luật.

### Các bước chi tiết
- [x] **P9.1 — Tải lên & Thẩm định Tài liệu Pháp lý (Hợp đồng / Quyết định PDF, DOCX, TXT)** *(Hoàn thành: `document_analyzer.py`, `POST /api/v1/documents/analyze`, quét 10 nhóm điều khoản rủi ro + thẻ trích dẫn mở trực tiếp trên Inspector)*
  - Thêm endpoint `POST /api/v1/documents/analyze` (dùng `pypdf` / `python-docx` đã có sẵn trong nhóm `ingestion`):
    - Người dùng đính kèm file HĐLĐ, phụ lục, thông báo nghỉ việc hoặc quyết định sa thải ngay tại ô Composer (nút `Rà soát HĐ`).
    - Hệ thống tự trích xuất các trường cốt lõi (loại HĐ, thời hạn, mức lương, điều khoản thử việc/làm thêm/chấm dứt) và rà soát các **điều khoản bất lợi / có dấu hiệu trái BLLĐ 2019–2026** kèm trích dẫn điều luật cụ thể.
  - *Deliverable:* Luồng upload + hiển thị báo cáo rà soát điều khoản rủi ro kèm nút mở điều luật gốc.

- [x] **P9.2 — Streaming Phản hồi Thời gian Thực (Server-Sent Events — SSE)** *(Hoàn thành: `POST /api/v1/query/stream` + `api.queryStream` + `parseSseFrames`)*
  - Thêm endpoint `POST /api/v1/query/stream`:
    - Phát sự kiện giai đoạn thật (`event: stage` — Query Analysis → Retrieval → Verification → Synthesis) thay cho bộ đếm giả lập trên client.
    - Stream từng đoạn nội dung `answer_text` rồi gửi trọn gói `done` (`QueryResponse`) cập nhật bảng Inspector.
  - *Deliverable:* Trải nghiệm streaming thời gian thực mượt mà, vẫn hỗ trợ nút **Dừng (`AbortController`)** tức thì.

- [x] **P9.3 — Lưu trữ Server (SQLite) & Hệ thống Thu thập Phản hồi Người dùng** *(Hoàn thành: `src/ct_legalrag/api/storage.py`, `/api/v1/sessions`, `/api/v1/feedback` & `/stats`, đồng bộ tự động trên Web UI)*
  - Khởi tạo cơ sở dữ liệu nhẹ **SQLite** (`data/app_state.db` — gitignored) bằng `sqlite3` chuẩn cho:
    - Lưu lịch sử phiên tư vấn (`sessions`) đồng bộ qua API (`GET/PUT/DELETE /api/v1/sessions`), giữ `localStorage` làm cache nhanh.
    - Lưu phản hồi `👍/👎` kèm lý do lỗi (`POST /api/v1/feedback`) như *"Sai điều luật / phiên bản"*, *"Thiếu ngoại lệ bảo vệ"*, *"Lập luận chưa sát tình huống"*, *"Tính toán chưa chính xác"*.
  - *Deliverable:* Dữ liệu đồng bộ bền vững trên server + endpoint thống kê tỷ lệ hài lòng người dùng.

- [x] **P9.4 — Lớp Ẩn danh Thông tin Nhạy cảm (PII Shield) & Xuất Biên bản PDF** *(Hoàn thành: `src/ct_legalrag/tools/pii_shield.py`, toggle `Ẩn danh PII` & `In / PDF`)*
  - Tạo bộ lọc tùy chọn (`mask_pii: true`) tự động thay họ tên cụ thể, số CCCD/CMND, SĐT, email, mã số thuế, STK và tên công ty bằng thẻ ẩn danh (`[HO_TEN_1]`, `[CCCD_1]`, `[SDT_1]`, `[EMAIL_1]`, `[CONG_TY_1]`) cục bộ trước khi gửi ra cloud API và khôi phục lại khi hiển thị cho người dùng!
  - Nâng cấp tính năng xuất biên bản: ngoài `.md`, thêm nút **In / PDF chuẩn Biên bản Tư vấn** (`printConsultationMemo` + `@media print`).
  - *Deliverable:* Kiểm chứng end-to-end 0% rò rỉ PII tới Cloud LLM + xuất biên bản In/PDF bằng 1 cú bấm.

- [x] **P9.5 — Kiểm thử Tự động Backend & Frontend (`pytest` + `Vitest`)** *(Hoàn thành: `65/65` Backend pytest + `5/5` Frontend Vitest + `npm run build` 0 lỗi)*
  - Viết unit test tự động cho SSE frame parser (`parseSseFrames`) và các tiện ích định dạng/xuất biên bản (`utils.tsx`) bằng **Vitest** (`frontend/src/__tests__/utils_and_sse.test.ts`).
  - Viết bộ kiểm thử tích hợp Backend `tests/test_phase9.py` phủ trọn Upload DOCX, SSE streaming, SQLite CRUD cô lập và PII Shield.
  - *Deliverable:* `uv run pytest -q` (`65/65`) và `npm run test && npm run build` (`5/5`) xanh 100%.

---

## PHASE 10: Hoàn thiện Giá trị Công bố Khoa học & Vận hành Bền vững (1–2 tuần — Ưu tiên P2)

### Mục tiêu
Khép kín các mắt xích học thuật còn mở cho khóa luận / bài báo hội nghị và sẵn sàng đóng gói triển khai thực tế.

### Các bước chi tiết
- [x] **P10.1 — Công cụ & Phiếu Chấm Human Evaluation Mù (Khép kín quy trình P5.4)** *(Hoàn thành hạ tầng: `scripts/compute_human_eval.py`, `human_eval_rater_1_blind.csv`, `human_eval_rater_2_blind.csv`, `human_eval_summary.md` & Mục 5.6 `docs/09_final_research_report.md` — sẵn sàng để 2 người chấm điền điểm thực tế)*
  - Chuẩn hóa 2 phiếu chấm mù tách rời (ẩn cột `blind_order`) cho 30 ca lấy mẫu phân tầng từ `experiments/results/human_eval_sample_30.csv` theo đúng hướng dẫn `experiments/results/human_eval_protocol.md`.
  - Xây script `scripts/compute_human_eval.py` tự tính **Cohen's Kappa** giữa 2 người chấm, giải mã `A/B -> M4/M5`, và tính hệ số tương quan **Spearman ρ** giữa điểm chuyên gia với chỉ số tự động `Condition Coverage` / `Answer Accuracy`.
  - Cập nhật Mục 5.6 vào `docs/09_final_research_report.md`.
  - *Deliverable:* `experiments/results/human_eval_summary.md`, 2 file phiếu mù & báo cáo cuối đã cập nhật.

- [x] **P10.2 — Xây dựng Bộ kiểm thử Ngoài phân phối (`OOD-50`) & So sánh Liên mô hình** *(Hoàn thành: `ood_50.jsonl` 50 câu 0 lỗi schema/rò rỉ + `V2_Live_Gemini_Hybrid` đạt `86.0% Answer Acc`, `100.0% Temporal Acc`, `90.3% Recall@10`)*
  - Biên soạn độc lập 50 tình huống đa chủ đề phủ 14 văn bản Corpus v2 (làm thêm giờ, thử việc, lương tối thiểu 2024 vs 2026, phạt NĐ 12/2022, BHXH 41/2024, TNLĐ 84/2015, Công đoàn 50/2024, HĐLĐ điện tử 337/2025, tranh chấp Điều 188–190) — **tách riêng khỏi `test.jsonl` Phase 5**.
  - Chạy thực nghiệm so sánh giữa cấu hình nghiên cứu (`Qwen3-4B` trên Test) và cấu hình V2 (`BM25+Graph`, `Hybrid Semantic V2`, `Gemini 3.5 Flash Lite + Hybrid V2` trên `OOD-50`).
  - *Deliverable:* `data/benchmark/ood_50.jsonl`, `experiments/results/ood_50_results.csv` + báo cáo `docs/11_v2_ood_and_cross_llm_eval.md`.

- [x] **P10.3 — Công cụ Theo dõi Cập nhật Văn bản Pháp luật (`scripts/check_legal_updates.py`)** *(Hoàn thành: kiểm tra toàn vẹn `7,202` đơn vị / `876/876` Điều Semantic v2, 0 lỗi + `--check-remote` + `build_version_transition`)*
  - Xây dựng công cụ kiểm tra tính toàn vẹn hiệu lực thời gian văn bản gốc, tùy chọn quét trực tuyến `vanban.chinhphu.vn` và hỗ trợ sinh gói chuyển tiếp phiên bản sửa đổi (`v2027-01`, tự đóng `effective_to` bản cũ và nối cạnh `AMENDS`/`REPLACES` trong đồ thị).
  - *Deliverable:* `scripts/check_legal_updates.py` + unit test xác minh chuyển tiếp phiên bản.

- [x] **P10.4 — Đóng gói Docker Production & CI/CD GitHub Actions** *(Hoàn thành: `Dockerfile.backend`, `Dockerfile.frontend`, `nginx.conf`, `docker-compose.prod.yml`, Rate-Limiter 60 RPM + JSON logging & `.github/workflows/ci.yml`)*
  - Tạo `Dockerfile.backend`, `Dockerfile.frontend` (Nginx reverse proxy `/api` tắt buffering để stream SSE mượt mà) và `docker-compose.prod.yml` chạy trọn bộ nền tảng chỉ bằng `docker compose -f docker-compose.prod.yml up -d`.
  - Bổ sung Sliding-Window Rate-Limiting phía server (`429 Retry-After`), Structured JSON Request Logging (`X-Request-ID`), và workflow `.github/workflows/ci.yml` tự chạy `ruff`, schema audit, `pytest`, `vitest` và `npm run build` trên mỗi commit/PR.
  - *Deliverable:* Nền tảng sẵn sàng deploy production với CI tự động (`67/67` tests passed, `5/5` Vitest passed).

---

## 2. Gợi ý thứ tự triển khai thực tế (nếu bạn chỉ có 1–2 tuần)

Nếu muốn **hiệu quả thấy rõ nhất trong thời gian ngắn nhất**, hãy đi theo đúng **Lộ trình Tinh gọn 4 bước**:

1. **P7.1 + P7.2** *(1–2 ngày):* Sửa sạch lỗi OCR NĐ 145 + đồng bộ Neo4j 13 sự kiện.
2. **P8.1** *(2 ngày):* Bật Semantic Vector Search (`gemini-embedding-001` hoặc Qdrant) ngay trên web local.
3. **P8.3 + P9.1** *(3–4 ngày):* Thêm `LegalCalculatorTool` + Upload đọc Hợp đồng lao động PDF/DOCX *(2 tính năng cực ăn điểm khi demo trực tiếp!)*.
4. **P10.1** *(song song):* Nhờ chấm xong 30 ca Human Evaluation để khép kín hoàn hảo báo cáo khoa học.
