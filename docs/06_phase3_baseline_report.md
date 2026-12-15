# BÁO CÁO KẾT QUẢ BASELINES M1–M4 & PHÂN TÍCH LỖI SƠ BỘ (PHASE 3 — GATE 3)

> **LLM dùng chung (cố định công bằng):** `Qwen/Qwen3-4B` (`temperature=0.0`, `seed=42`, `enable_thinking=False`)  
> **Embedding / Reranker:** `BAAI/bge-m3` (3,976 units, 1024-dim) + `BAAI/bge-reranker-v2-m3` (`top_n=8`)  
> **Hạ tầng thực nghiệm:** Qdrant (`vn_labor_law_termination`, 3,976 vectors) + BM25 (`bm25_index.pkl`) + Neo4j (`4,026` nodes / `4,914` edges) + Dual-T4 vLLM Kaggle batch (`vanngothu/ct-legalrag-baselines-v6`, `COMPLETE`).  
> **Theo dõi thực nghiệm:** Đã log đủ **8/8 runs** (`M1–M4` × `dev`/`test`) vào MLflow Experiment `ct-legalrag-labor-law` (`http://localhost:5000/#/experiments/1`).  
> **Nguyên tắc chống rò rỉ (Anti-Leakage):** Toàn bộ Mục 3 & notebook `notebooks/01_baseline_error_analysis.ipynb` **CHỈ** phân tích trên `dev.jsonl` (50 câu); `test.jsonl` (150 câu) chỉ ghi nhận bảng điểm tổng hợp đóng băng để đối chứng ở Phase 5.

---

## 1. Bảng kết quả tổng hợp 9 chỉ số trên `dev.jsonl` (50 câu)

| Hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Halluc. Cit ↓ | Cond. Cov | Exc. Cov | Answer Acc | Faithful | Latency (s) | MLflow Run ID |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **M1_naive_rag** | 53.6% | 69.9% | 0.583 | 78.2% | 40.7% | 0.5% | 78.0% | 69.4% | **52.0%** | 78.0% | 70.40 | `ec866bef` |
| **M2_hybrid_rag** | 64.7% | 72.9% | 0.616 | 74.1% | 48.3% | **0.0%** | 83.0% | **77.8%** | 45.0% | 80.1% | 74.37 | `1b9735c5` |
| **M3_graph_rag** | 64.7% | 73.9% | 0.616 | 74.6% | 47.6% | **0.0%** | 81.0% | **77.8%** | 49.0% | 80.7% | 73.83 | `ede31fbc` |
| **M4_temporal_rag** | **65.9%** | **82.2%** | **0.779** | **95.5%** | **57.1%** | 0.5% | **84.0%** | 63.9% | 46.0% | **82.0%** | 76.75 | `c78301d7` |

## 2. Bảng kết quả đối chứng đóng băng trên `test.jsonl` (150 câu)

| Hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Halluc. Cit ↓ | Cond. Cov | Exc. Cov | Answer Acc | Faithful | Latency (s) | MLflow Run ID |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **M1_naive_rag** | 54.2% | 62.4% | 0.594 | 77.9% | 42.5% | 1.4% | 75.4% | 66.7% | **55.3%** | 78.1% | 68.76 | `a4ccfa05` |
| **M2_hybrid_rag** | 63.9% | 74.1% | 0.663 | 76.8% | 50.2% | 0.8% | 78.0% | **83.3%** | 52.3% | 80.9% | 78.84 | `403d3dc7` |
| **M3_graph_rag** | 64.4% | 75.3% | 0.662 | 77.3% | 50.3% | **0.6%** | 78.6% | 78.1% | 53.3% | 81.8% | 79.79 | `ba1eacd1` |
| **M4_temporal_rag** | **70.6%** | **79.9%** | **0.826** | **98.4%** | **58.4%** | 0.7% | **82.3%** | 81.6% | 54.3% | **82.6%** | 79.94 | `f0f8988e` |

### Nhận xét then chốt từ bảng đối chứng M1–M4
1. **Truy xuất & Thời gian cải thiện rõ rệt theo từng nấc (xác nhận giá trị của C2):**
   - `M1 → M2` (thêm BM25 + RRF + BGE-Reranker): `Recall@5` tăng **+9.7%** (`54.2% → 63.9%` test), `Citation F1` tăng **+7.7%**.
   - `M3 → M4` (thêm Temporal Filter trên Dense + BM25 + Graph): `Recall@5` vọt lên **70.6%** (+16.4% so với M1), `MRR` đạt **0.826** (+0.232), `Citation F1` đạt **58.4%** (+15.9%), và **`Temporal Accuracy` vọt từ 77.3% lên 98.4% (+21.1%)**!
2. **Khoảng trống nghiên cứu (Research Gap) lộ diện cực kỳ rõ nét:**
   - Dù `M4_temporal_rag` đã đạt **98.4% Temporal Accuracy** và **79.9% Recall@10**, **`Answer Accuracy` của cả 4 baseline đều chạm trần quanh 45–52% (dev) / 52.3–55.3% (test)**!
   - Điều này chứng minh bằng thực nghiệm rằng: **truy xuất tốt và lọc hiệu lực thời gian tốt là điều kiện cần, nhưng CHƯA ĐỦ cho mô hình nhỏ `Qwen3-4B`** suy luận đúng tình huống pháp luật lao động nhiều điều kiện và ngoại lệ.

---

## 3. Phân tích lỗi chuyên sâu (P3.7 — CHỈ trên `dev.jsonl`, 50 câu)

### 3.1. Phân rã `Answer Accuracy` & `Temporal Accuracy` theo 6 nhóm câu hỏi (`dev.jsonl`)

| Hệ thống | Q1_lookup | Q2_condition | Q3_exception | Q4_multihop | Q5_temporal (Ans / Temp) | Q6_compare (Ans / Temp) | Underspecified (5 câu) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **M1_naive_rag** | 33.3% | **70.0%** | 60.0% | **36.4%** | **28.6%** / 71.4% | **83.3%** / 72.9% | **20.0%** (1/5) |
| **M2_hybrid_rag** | 16.7% | 50.0% | **80.0%** | 27.3% | 14.3% / 64.3% | 75.0% / 61.1% | **20.0%** (1/5) |
| **M3_graph_rag** | 16.7% | 60.0% | **80.0%** | **36.4%** | 14.3% / 64.3% | 75.0% / 61.1% | **20.0%** (1/5) |
| **M4_temporal_rag** | **50.0%** | 60.0% | 70.0% | 18.2% | **28.6%** / **85.7%** | 50.0% / **83.3%** | **0.0%** (0/5) |

### 3.2. Phân loại 5 nhóm lỗi pháp lý định lượng trên `dev.jsonl` (trên 50 câu)

| Hệ thống | Sai hiệu lực thời gian | Bỏ sót điều kiện bắt buộc | Bỏ sót ngoại lệ ẩn | Đoán liều câu thiếu dữ kiện (/5) | Bịa/lệch trích dẫn | Rỗng JSON/trích dẫn |
|---|---:|---:|---:|---:|---:|---:|
| **M1_naive_rag** | 20 | 14 | 6 | 4 / 5 | 1 | 4 / 50 |
| **M2_hybrid_rag** | 27 | 11 | **5** | 4 / 5 | **0** | 3 / 50 |
| **M3_graph_rag** | 26 | 12 | **5** | 4 / 5 | **0** | **2 / 50** |
| **M4_temporal_rag** | **4** | **10** | 7 | 5 / 5 | 1 | 4 / 50 |

### 3.3. 4 Cơ chế gây lỗi hệ thống (Failure Taxonomy) & Giải pháp trực tiếp cho **M5 CT-LegalRAG (Phase 4)**

1. **Lỗi 1 — Lỗi gán nhãn phán quyết (`FACTUAL_EXPLANATION → LEGAL`: 10–13 / 50 câu trên cả M1–M4):**
   - Với các câu hỏi tra cứu quy định, tính mức trợ cấp hoặc so sánh trước–sau (`Q1_lookup`, `Q4_multihop`, `Q5_temporal`, `Q6_compare`), prompt 1 bước khiến `Qwen3-4B` kết luận nhầm là `LEGAL` (10–13 lần/50 câu) thay vì `FACTUAL_EXPLANATION`.
   - *Thiết kế M5 (Module 1 — Query Understanding):* Phân loại tường minh ý định câu hỏi (`COMPLIANCE_CHECK` vs `FACTUAL_LOOKUP` vs `TEMPORAL_COMPARISON`) trước khi truy xuất và tổng hợp.

2. **Lỗi 2 — Kết luận liều trên tình huống thiếu dữ kiện (`Underspecified`: M1–M3 sai 4/5; M4 sai 5/5 = 0%):**
   - Ví dụ trên `dev`: `BENCH_131`, `BENCH_132`, `BENCH_136`, `BENCH_138` thiếu điều kiện bắt buộc (ví dụ không rõ loại HĐLĐ, có thuộc nhóm bảo vệ đặc biệt Điều 37 hay không, thời gian báo trước) nhưng M4 vẫn tự tin phán `LEGAL` ở **100% (5/5)** trường hợp.
   - *Thiết kế M5 (Module 2 + Module 4 — C1 & C3 Missing-Info Gate):* Phân rã tình huống thành danh sách `:LegalCondition` & `:LegalException` bắt buộc từ Neo4j và khóa cứng cổng suy luận (`CONDITIONAL_NEED_INFO`) khi bất kỳ điều kiện bắt buộc hoặc ngoại lệ nghi ngờ nào ở trạng thái `MISSING_INFO`.

3. **Lỗi 3 — Bỏ sót điều kiện bắt buộc (`10–14/50`) & ngoại lệ ẩn (`5–7/50`), làm đảo ngược kết luận (`ILLEGAL ↔ LEGAL`: 7–8/50 câu):**
   - Đáng chú ý: `Exception Coverage` của M4 thậm chí giảm từ `77.8%` (M2/M3) xuống `63.9%` trên `dev` (ví dụ `BENCH_069`, `BENCH_083`, `BENCH_127`), vì truy xuất theo độ tương đồng bề mặt không chủ động kéo các điều khoản ngoại lệ bảo vệ (Điều 37 BLLĐ, Điều 35 khoản 2, Điều 122 khoản 4).
   - *Thiết kế M5 (C1 Graph-guided Condition Decomposition + C3 Corrective Loop):* Tự động truy vấn Neo4j `(:LegalEvent)-[:REQUIRES_CONDITION|HAS_EXCEPTION]->()-[:DEFINED_IN]->(:LegalUnit)` để **luôn đưa điều khoản điều kiện & ngoại lệ vào ngữ cảnh**, đồng thời chạy tối đa 1 vòng truy xuất bổ sung nếu điều kiện nào chưa có bằng chứng.

4. **Lỗi 4 — Sai hiệu lực thời gian tồn dư (`4/50` ở M4 so với `20–27/50` ở M1–M3) & lệch phiên bản trích dẫn:**
   - Ở `M1–M3`, hệ thống thường xuyên trích dẫn `10-2012-QH13` (BLLĐ 2012 hết hiệu lực) hoặc `38-2013-QH13` (Luật Việc làm 2013) cho sự kiện năm 2026 (`BENCH_006`, `BENCH_011`, `BENCH_014`).
   - Ở `M4`, 4 lỗi còn sót đến từ mốc thời gian cận biên (`BENCH_169`: `2026-06-28`, chỉ trước mốc hiệu lực `2026-07-01` của Luật 113/2025 đúng 3 ngày nhưng regex bỏ sót ngày) và bịa nhãn phiên bản (`BENCH_083`: viết nhầm `v2019` thay vì `v2021`).
   - *Thiết kế M5 (C2 + C3 Citation Grounding):* Kết hợp trích xuất thời điểm bằng LLM + Regex (hỗ trợ mốc cận biên và so sánh 2 mốc ngày) và kiểm chứng/chuẩn hóa hậu kỳ mọi `unit_id` trích dẫn chỉ nằm trong tập bằng chứng hợp lệ tại `event_date`.

---

## 4. Xác nhận Gate 3 (Checklist hoàn thành Phase 3)

- [x] **P3.1:** Qdrant `vn_labor_law_termination` (`3,976` vectors BGE-M3 + 6 payload indexes) & BM25 (`data/processed/bm25_index.pkl`) đã dựng và kiểm thử (`16/16` pytest PASSED).
- [x] **P3.2:** Bộ đánh giá 9 chỉ số + MLflow logger hoàn chỉnh, chạy sạch trên mock oracle và dữ liệu thật.
- [x] **P3.3–P3.6:** Đã chạy đủ 4 baseline công bằng (`M1–M4`) trên cả `dev.jsonl` (50) và `test.jsonl` (150) với cùng `Qwen/Qwen3-4B`, log đủ **8/8 runs** lên MLflow.
- [x] **P3.7:** Đã hoàn thành báo cáo phân tích lỗi `docs/06_phase3_baseline_report.md`, dữ liệu định lượng `results/dev_error_analysis_p3_7.json` và notebook tái lập `notebooks/01_baseline_error_analysis.ipynb` **chỉ dùng `dev.jsonl`** (0 rò rỉ `test.jsonl`).
