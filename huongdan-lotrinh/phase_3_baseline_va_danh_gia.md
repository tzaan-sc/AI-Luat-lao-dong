# HƯỚNG DẪN CHI TIẾT PHASE 3: INDEXING, BỘ ĐO 9 CHỈ SỐ & 4 BASELINE M1–M4

> **Thời lượng dự kiến:** 1–2 tuần *(hoặc nén gọn 4–6 ngày theo từng chặng)*  
> **Đối chiếu lộ trình:** `ROADMAP.md` (mục `PHASE 3`: `P3.1` → `P3.7` + **Gate 3**) & `configs/experiment.yaml`  
> **Hạ tầng cần dùng:**  
> - **Chặng 1 & Chặng 2:** Máy local + Docker (`qdrant`, `neo4j`, `mlflow`) + tùy chọn **Kaggle GPU** để tạo embedding `BGE-M3` trong ~35 giây.  
> - **Chặng 3 (Chạy M1–M4):** Mở thêm notebook **Kaggle GPU T4 x2** (`notebooks/kaggle_qwen3_server.ipynb`) phục vụ `Qwen/Qwen3-4B` (và tùy chọn endpoint `BGE-M3` / `BGE-Reranker-v2-m3`) qua Cloudflare Tunnel.

---

## 1. Bức tranh tổng thể: Nguyên tắc công bằng khoa học khi xây M1–M4

Để chứng minh phương pháp đề xuất **CT-LegalRAG (M5)** thực sự vượt trội ở Phase 4–5, cả 4 baseline `M1–M4` phải tuân thủ **3 nguyên tắc đối chứng nghiêm ngặt**:

1. **Cùng 1 Corpus & 1 LLM:** Cả M1–M5 đều truy xuất từ đúng **3,976 `:LegalUnit`** (`data/processed/legal_units.jsonl`) + **Neo4j Temporal Graph** (`4,026` nút, `4,914` cạnh) và dùng chung `Qwen/Qwen3-4B` (`temperature = 0.0`, `seed = 42`, tách sạch khối `<think>...</think>` nếu có).
2. **Tăng dần đúng 1 năng lực mỗi bậc (Controlled Ladder):**

| ID | Hệ thống | Dense (`BGE-M3`) | Sparse (`BM25`) | Rerank (`bge-reranker-v2-m3`) | Graph (Neo4j 1–2 hop) | Temporal Filter | Condition Decomp. & Verifier (Phase 4) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **M1** | Naive RAG | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **M2** | Hybrid RAG | ✅ | ✅ (RRF) | ✅ | ❌ | ❌ | ❌ |
| **M3** | Static GraphRAG | ✅ | ✅ (RRF) | ✅ | ✅ *(tĩnh)* | ❌ | ❌ |
| **M4** | Temporal RAG | ✅ | ✅ (RRF) | ✅ | ✅ *(lọc ngày)* | ✅ | ❌ |
| **M5** | **CT-LegalRAG** *(Phase 4)* | ✅ | ✅ (RRF) | ✅ | ✅ *(lọc ngày + ontology)* | ✅ | ✅ |

3. **Chống rò rỉ dữ liệu tuyệt đối:** Trong Phase 3, mọi bước tinh chỉnh kỹ thuật (tokenizer BM25, định dạng prompt, ngưỡng cắt top-k, phân tích lỗi ở `P3.7`) **CHỈ được xem trên `dev.jsonl` (50 câu)**. Tập `test.jsonl` (150 câu) chỉ chạy **1 lần đóng băng** khi mỗi baseline đã hoàn thiện để ghi số liệu chuẩn lên MLflow.

---

## 2. Lộ trình chia thành 4 Chặng nhỏ (`P3.1` → `P3.7`)

---

### Chặng 1 (`P3.1`): Dựng tầng Indexing dùng chung — Qdrant (`BGE-M3`) & BM25 (`Underthesea`) *(Ngày 1–2)*

#### 1. Khởi chạy đủ 3 container Docker
```powershell
docker compose up -d --wait
docker compose ps
```
Kiểm tra cả 3 dịch vụ `Up (healthy)`:
- **Qdrant:** `http://localhost:6333/dashboard`
- **Neo4j:** `http://localhost:7474` *(đã có 4,026 nút & 4,914 cạnh từ Phase 2)*
- **MLflow:** `http://localhost:5000`

#### 2. Xây dựng chỉ mục Sparse BM25 tiếng Việt bảo toàn số hiệu luật (`src/ct_legalrag/indexing/build_bm25.py`)
- Cài thư viện nhẹ cho BM25 (`rank-bm25`, `underthesea` hoặc tokenizer tiếng Việt chuyên luật).
- **Kỹ thuật quan trọng cho tiếng Việt pháp lý:** Trước khi tách từ, bảo vệ nguyên cụm định danh pháp lý bằng custom regex (VD: `45/2019/QH14`, `145/2020/NĐ-CP`, `74/2025/QH15`, `337/2025/NĐ-CP`, `Điều 36`, `Khoản 2`, `Điểm a`, `120 ngày`, `07 tháng`) để BM25 bắt chính xác trích dẫn và con số pháp lý!
- Văn bản đưa vào index ghép `context_header + "\n" + text` cho từng `LegalUnit`.
- Lưu chỉ mục xuống `data/processed/bm25_index.pkl` *(đã nằm trong `.gitignore`)*.

#### 3. Tạo Embedding `BAAI/bge-m3` & Nạp vào Qdrant (`src/ct_legalrag/indexing/build_vector_index.py`)
- Mỗi điểm vector trong Qdrant collection `vn_labor_law_termination` (cosine distance, `1024` chiều) mang đầy đủ **Payload Metadata có đánh Payload Index** để lọc thời gian cực nhanh (`< 5 ms`):
  - `unit_id`, `doc_code`, `version_tag`, `hierarchy_level`, `article_number`, `clause_number`, `point_label`
  - `effective_from_int` (số nguyên `YYYYMMDD`, VD `20260701`) và `effective_to_int` (số nguyên `YYYYMMDD` hoặc `99991231` nếu còn hiệu lực!) → giúp Qdrant chạy Range Filter `effective_from_int <= t_int AND effective_to_int >= t_int` chính xác tuyệt đối!
  - `status`, `context_header`, `text`, `topic_tags`
- **Mẹo tăng tốc phần cứng (Kaggle GPU vs Local CPU):**
  - Nếu chạy `BAAI/bge-m3` (568M tham số) trên CPU máy local cho 3,976 đoạn văn: mất khoảng ~15–25 phút.
  - **Phương án nhanh (khuyên dùng):** Cung cấp sẵn notebook/script nhẹ `notebooks/kaggle_embed_bge_m3.ipynb` chạy trên **Kaggle GPU T4** để sinh ma trận vector `embeddings_bge_m3.npy` (`3976 × 1024`, ~16 MB) trong **< 45 giây**, tải về `data/processed/` rồi nạp vào Qdrant local trong **3 giây**! *(Và khi chạy query ở Chặng 3 có thể phục vụ `BGE-M3` + `BGE-Reranker-v2-m3` ngay cùng server Kaggle GPU hoặc chạy nhẹ trên máy local vì chỉ 50–150 câu query.)*

- **Đầu ra bắt buộc (`P3.1`):**
  - Collection Qdrant `vn_labor_law_termination` có đúng **3,976 vectors** + Payload Index cho `effective_from_int`, `effective_to_int`, `doc_code`, `hierarchy_level`.
  - File `data/processed/bm25_index.pkl` truy vấn kiểm thử tốt (top-5 trả đúng Điều 36/37, Điều 7 NĐ 145, Điều 38 Luật 74/2025, Điều 139 mới).

---

### Chặng 2 (`P3.2`): Xây dựng Bộ đánh giá 9 chỉ số & MLflow Evaluation Harness *(Ngày 2–3)*

#### Kiến trúc mô-đun `src/ct_legalrag/evaluation/`
1. **`schemas.py`**: Chuẩn hóa kết quả đầu ra thống nhất (`PredictionRecord`) mà mọi hệ thống M1–M5 đều phải trả về:
   - `id`, `system_name`, `predicted_verdict` (`LEGAL` | `ILLEGAL` | `CONDITIONAL_NEED_INFO` | `FACTUAL_EXPLANATION`)
   - `retrieved_unit_ids` (danh sách xếp hạng top-K từ bộ truy xuất)
   - `cited_unit_ids` (danh sách trích dẫn mà LLM thực sự viện dẫn trong câu trả lời)
   - `checked_conditions` & `checked_exceptions` (danh sách điều kiện & ngoại lệ hệ thống đã phân tích kèm trạng thái)
   - `answer_text` (câu trả lời hoàn chỉnh tiếng Việt)
   - `latency_sec`, `prompt_tokens`, `completion_tokens`
2. **`metrics.py`**: Cài đặt chính xác, có unit test cho **toàn bộ 9 chỉ số** (khớp `configs/experiment.yaml`):
   - **Tầng Truy xuất (Deterministic 100%):**
     1. `Recall@5`, `Recall@10` — tính ở cả 2 mức: **Exact/Hierarchical match** (khớp đúng `unit_id` hoặc cha/con cùng Điều–Khoản trong `gold_citations`, tránh phạt oan khi truy xuất đúng Điều/Khoản chứa Điểm chuẩn).
     2. `MRR` (Mean Reciprocal Rank) — thứ hạng nghịch đảo của căn cứ chuẩn đầu tiên.
     3. `Temporal Accuracy` — tỷ lệ câu hỏi mà **100% căn cứ được trích dẫn/truy xuất** thỏa mãn hiệu lực thời gian tại `event_date` (và bao phủ đúng 2 mốc với `Q6_compare`).
   - **Tầng Trích dẫn & Bao phủ Pháp lý (Đóng góp đo lường cốt lõi):**
     4. `Citation Precision / Recall / F1` + `Hallucinated Citation Rate` (tỷ lệ trích dẫn không tồn tại trong corpus hoặc ngoài tập ngữ cảnh truy xuất).
     5. `Condition Coverage` — tỷ lệ `required_conditions` trong Ground Truth được câu trả lời đề cập và đánh giá đúng trạng thái (`SATISFIED` / `VIOLATED` / `MISSING_INFO`).
     6. `Exception Coverage` — tỷ lệ `applicable_exceptions` trong Ground Truth được phát hiện và đánh giá đúng (`TRIGGERED_VIOLATED` / `TRIGGERED_WAIVED` / `MISSING_INFO`).
   - **Tầng Câu trả lời & Hiệu năng:**
     7. `Answer Accuracy` — khớp chính xác `predicted_verdict == gold_verdict` (và với `FACTUAL_EXPLANATION` kết hợp đối chiếu nội dung trọng tâm của `gold_answer_summary`).
     8. `Faithfulness` — mức độ các phát biểu trong `answer_text` bám sát nguyên văn điều khoản truy xuất được (kiểm chứng câu-bằng-chứng bằng verifier/LLM-as-a-Judge có cấu trúc, tái lập với `temperature = 0`).
     9. `Latency (s/query)` & `Token Usage`.
3. **`eval_runner.py`**:
   - Chạy bất kỳ hệ thống nào (`M1`–`M5` hoặc `MockSystem`) trên `dev.jsonl` hoặc `test.jsonl`.
   - Tính điểm tổng thể **và** bảng phân rã theo từng nhóm `Q1_lookup` → `Q6_compare` + nhóm `is_underspecified = true`.
   - Tự động lưu file dự đoán chi tiết `results/<run_name>_<split>.jsonl` và log toàn bộ params, git commit hash, metrics, artifacts lên **MLflow** (`http://localhost:5000`).

- **Đầu ra bắt buộc (`P3.2`):** Chạy `uv run pytest tests/test_evaluation.py` và `uv run python scripts/run_eval.py --system mock --split dev` thành công, thấy run xuất hiện đẹp trên MLflow UI (`:5000`).

---

### Chặng 3 (`P3.3` → `P3.6`): Triển khai & Chạy 4 Baseline `M1`, `M2`, `M3`, `M4` *(Ngày 3–5)*

#### Kiến trúc sạch trong `src/ct_legalrag/retrieval/` & `src/ct_legalrag/generation/`
- `llm_client.py`: OpenAI-compatible client gọi `Qwen/Qwen3-4B` (hỗ trợ cả Kaggle vLLM Tunnel lẫn Ollama local), tự động tách thẻ `<think>...</think>`, retry có kiểm soát, parse Structured JSON an toàn và đếm `prompt_tokens` / `completion_tokens`.
- `baselines.py`: Hiện thực hóa 4 lớp kế thừa rõ ràng theo đúng `configs/experiment.yaml`:
  1. **`M1_NaiveRAG` (`P3.3`):** Qdrant `BGE-M3` dense search (`top_k = 8`, không lọc thời gian) → prompt QA pháp lý chuẩn → `Qwen3-4B`.
  2. **`M2_HybridRAG` (`P3.4`):** Dense (`top_k = 20`) + BM25 Underthesea (`top_k = 20`) → Reciprocal Rank Fusion (`rrf_k = 60`) → `BGE-Reranker-v2-m3` (`top_n = 8`) → `Qwen3-4B`.
  3. **`M3_StaticGraphRAG` (`P3.5`):** Lấy hạt giống từ Hybrid (`M2`) → mở rộng 1–2 hop trên Neo4j theo `REFERENCES`, `GUIDES`, `EXCEPTION_OF` *(KHÔNG lọc theo `effective_from`/`effective_to`)* → chọn/rerank `top_k = 8` → `Qwen3-4B`.
  4. **`M4_TemporalRAG` (`P3.6`):** Trích xuất `event_date` (và `comparison_date` cho câu so sánh; nếu không nêu dùng `default_reference_date = 2026-12-10`) → áp dụng **Temporal Filter** đồng bộ trên cả Qdrant (`effective_from_int <= t <= effective_to_int`), BM25, và Neo4j Graph Expansion → rerank `top_k = 8` → `Qwen3-4B`.

#### Quy trình chạy thực nghiệm chuẩn
1. Chạy cả 4 baseline `M1`, `M2`, `M3`, `M4` trên **`dev.jsonl` (50 câu)** trước để kiểm tra vận hành trơn tru và làm phân tích lỗi ở `P3.7`.
2. Sau khi xác nhận pipeline ổn định (không còn lỗi kỹ thuật/format), chạy khóa sổ cả `M1–M4` trên **`test.jsonl` (150 câu)** và log lên MLflow. *(Tuyệt đối không mở xem chi tiết các câu sai của `test.jsonl` trong Phase 3–4!)*

---

### Chặng 4 (`P3.7` & Gate 3): Phân tích lỗi sơ bộ trên `dev.jsonl` & Chốt Gate 3 *(Ngày 5–6)*

- Viết script/notebook `notebooks/01_baseline_error_analysis.ipynb` (và bản tóm tắt Markdown) **chỉ trên tập `dev.jsonl` (50 câu)** phân loại định lượng 5 nhóm lỗi chính của `M1–M4`:
  1. **Temporal Anachronism Error** (trích nhầm Luật 38/2013 cho câu 2026, hoặc Điều 139 bản 6 tháng cho sinh con thứ 2 sau 01/07/2026, hoặc BLLĐ 2019 cho năm 2020) → kỳ vọng `M1–M3` cao, `M4` giảm mạnh!
  2. **Missing Mandatory Condition Error** (dẫn đúng Điều 36 nhưng quên kiểm tra quy chế đánh giá / thời hạn báo trước / thủ tục thông báo UBND cấp tỉnh 30 ngày) → bằng chứng trực tiếp cho đóng góp **C1**!
  3. **Missed Hidden Exception Error** (bỏ sót Điều 37, Điều 137.3, Điều 177.3, ngành đặc thù 120 ngày NĐ 145 Điều 7, hoặc miễn báo trước Điều 35.2) → bằng chứng trực tiếp cho đóng góp **C3**!
  4. **Premature Verdict on Underspecified Queries** (trên 5 câu thiếu dữ kiện của `dev.jsonl`, `M1–M4` tự đoán `LEGAL`/`ILLEGAL` thay vì kết luận `CONDITIONAL_NEED_INFO` và liệt kê dữ kiện còn thiếu) → bằng chứng rõ rệt nhất cho **CT-LegalRAG**!
  5. **Citation Hallucination / Mismatch**.

---

## 3. Cổng kiểm soát GATE 3 (Kiểm tra trước khi sang Phase 4)

- [ ] Qdrant collection `vn_labor_law_termination` nạp đủ `3,976` vector `BGE-M3` + Payload Index thời gian; BM25 index sẵn sàng và pass test truy vấn.
- [ ] Bộ đánh giá 9 chỉ số (`src/ct_legalrag/evaluation/`) pass 100% unit tests và log đầy đủ lên MLflow (`:5000`).
- [ ] Có bảng kết quả đối chứng đầy đủ của cả 4 baseline **`M1`, `M2`, `M3`, `M4`** trên `dev.jsonl` (50 câu) và `test.jsonl` (150 câu) đã lưu trên MLflow (đóng băng `configs/experiment.yaml` & metrics từ thời điểm này).
- [ ] Hoàn thành phân tích lỗi sơ bộ của `M1–M4` trên **`dev.jsonl`** (không chạm `test.jsonl`) để định hướng trực tiếp cho thiết kế `M5 CT-LegalRAG` ở Phase 4.
