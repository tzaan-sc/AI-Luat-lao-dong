# CT-LegalRAG: Hệ thống Truy xuất và Suy luận Pháp luật Lao động Việt Nam Có Nhận Thức Điều Kiện, Ngoại Lệ và Hiệu Lực Theo Thời Gian

> **Tác giả / Dự án:** `CT-LegalRAG` — LegalTech AI Research Project (`AI-Luat-lao-dong`)  
> **Phạm vi thực nghiệm:** Pháp luật Lao động Việt Nam — Chủ đề Chấm dứt Hợp đồng Lao động (cập nhật mốc hiệu lực tháng 12/2026)  
> **Mã nguồn & Tái lập:** Repository GitHub `tzaan-sc/AI-Luat-lao-dong` (15 runs MLflow, 34 unit/integration tests PASS)

---

## Tóm tắt (Abstract)

Các hệ thống Hỏi đáp Pháp luật (Legal QA) dựa trên Retrieval-Augmented Generation (RAG) và GraphRAG hiện đại vẫn gặp ba hạn chế nghiêm trọng khi áp dụng vào tình huống pháp luật lao động Việt Nam bằng các mô hình ngôn ngữ cỡ nhỏ (SLM ~4B tham số): *(i) lỗi sai hiệu lực thời gian* (trích dẫn văn bản đã hết hiệu lực hoặc sửa đổi), *(ii) bỏ sót điều kiện bắt buộc và ngoại lệ bảo vệ ẩn* dù truy xuất đúng điều luật chính, và *(iii) kết luận vội vàng* hoặc nhầm phán quyết giữa câu hỏi tra cứu và kiểm tra tính hợp pháp.

Nghiên cứu này đề xuất **CT-LegalRAG (Condition-aware Temporal Legal RAG)** — một kiến trúc suy luận 5 module tích hợp: **(C1)** phân rã tình huống hướng dẫn bởi đồ thị Ontology pháp luật thành danh sách điều kiện bắt buộc và ngoại lệ ẩn; **(C2)** truy xuất lai kết hợp vector (BGE-M3), từ khóa chuyên ngành (BM25), đồ thị pháp luật có hiệu lực thời gian (Neo4j) và lát cắt kép cho câu hỏi so sánh; **(C3)** bộ kiểm chứng Ma trận Điều kiện–Bằng chứng kèm vòng truy xuất bổ sung (Corrective Loop), bộ kiểm tra nhất quán tất định (Consistency Guard) và hậu kiểm trích dẫn; cùng **(C4)** bộ benchmark **VN-LaborTermination-CTBench-2026** gồm 200 tình huống thực tế phủ đủ văn bản có hiệu lực năm 2026 (Bộ luật Lao động hợp nhất `18/VBHN-VPQH`, Nghị định `145/2020/NĐ-CP`, Luật Việc làm `74/2025/QH15`, Nghị định `337/2025/NĐ-CP` và các mốc lịch sử `10/2012/QH13`, `38/2013/QH13`).

Thực nghiệm đối chứng công bằng trên cùng mô hình `Qwen/Qwen3-4B` trên tập `test.jsonl` (150 câu đóng băng) cho thấy **CT-LegalRAG (M5)** vượt trội toàn bộ 4 hệ thống đối chứng (`M1` Naive RAG, `M2` Hybrid RAG, `M3` GraphRAG, `M4` Temporal RAG): đạt **Recall@5 = 76.7%** (+22.5% so với M1, +6.1% so với M4, $p < 0.001$), **Temporal Accuracy = 99.4%** (+21.7% so với M1, $p < 0.001$), **Hallucinated Citation Rate = 0.0%**, **Condition Coverage = 94.6%** (+10.9% so với M4, $p < 0.001$), **Exception Coverage = 90.3%** (+20.2% so với M1, $p < 0.01$), và **Answer Accuracy = 64.0%** (+9.7% so với M4 trên `test`, và **71.0%** / +23.0% trên `dev`). Nghiên cứu cắt bỏ (Ablation Study) xác nhận C3 Verifier (-9.7% Answer Acc, -14.9% Exc. Cov khi loại bỏ), C1 Decomposition (-6.0% Answer Acc, -7.8% Exc. Cov) và C2 Temporal Filter (-12.8% Temporal Acc, -8.0% Recall@5) đều đóng góp thực chất.

---

## 1. Mở đầu (Introduction)

### 1.1. Bối cảnh và bài toán thực tế
Trong thực tiễn quan hệ lao động tại Việt Nam, tranh chấp về **chấm dứt hợp đồng lao động (HĐLĐ)** chiếm tỷ trọng lớn nhất. Khác với bài toán hỏi đáp kiến thức tổng quát nơi câu trả lời nằm trong một đoạn văn đơn lẻ, kết luận pháp lý về chấm dứt HĐLĐ đòi hỏi đồng thời phải đối chiếu nhiều tầng điều kiện và ngoại lệ:
- **Căn cứ pháp lý:** lý do chấm dứt có thuộc các trường hợp luật định (Điều 34, 35, 36, 42, 43, 125 Bộ luật Lao động) hay không?
- **Điều kiện thủ tục và thời hạn báo trước:** 45 ngày, 30 ngày, 03 ngày làm việc, 120 ngày đối với ngành nghề đặc thù (Điều 7 Nghị định `145/2020/NĐ-CP`), hay trình tự họp kỷ luật báo trước 05 ngày làm việc (Điều 70 Nghị định `145/2020/NĐ-CP`)?
- **Ngoại lệ bảo vệ ẩn:** người lao động có đang mang thai, nghỉ thai sản, nuôi con dưới 12 tháng tuổi, đang điều trị ốm đau/tai nạn lao động, đang nghỉ hằng năm (Điều 37, Điều 122.4), hay là thành viên ban lãnh đạo tổ chức đại diện NLĐ (Điều 177.3)?
- **Yếu tố hiệu lực theo thời gian (Temporal Validity):** tại mốc tháng 12/2026, pháp luật lao động Việt Nam vừa trải qua đợt chuyển giao lịch sử — **Luật Việc làm `74/2025/QH15`** thay thế Luật `38/2013/QH13` từ `01/01/2026`, **Nghị định `337/2025/NĐ-CP`** về HĐLĐ điện tử có hiệu lực từ `01/01/2026`, và **Luật Dân số `113/2025/QH15`** sửa đổi khoản 1 Điều 139 BLLĐ tăng thời gian nghỉ thai sản khi sinh con thứ hai từ 06 lên 07 tháng từ `01/07/2026`. Cùng một câu hỏi xảy ra ngày `28/06/2026` và ngày `20/08/2026` cho hai đáp án hoàn toàn khác nhau.

### 1.2. Khoảng trống nghiên cứu (Research Gap) & Câu hỏi nghiên cứu
Khảo sát hệ thống các công trình công bố gần nhất (gồm *Cross-Lingual Legal QA for Vietnamese Labour Law*, NLLP 2026; *LegalGraphRAG*, ACL 2026; và *Vietnamese Legal QA with KG+RAG*, DS Journals 2026) chỉ ra: các hệ thống hiện nay đã giải quyết tốt phần lớn bài toán truy xuất văn bản và bảo toàn trích dẫn, nhưng **chưa giải quyết triệt để tính đầy đủ của điều kiện bắt buộc, ngoại lệ ẩn và tính nhất quán hiệu lực thời gian** khi vận hành trên mô hình cỡ nhỏ (`4B`).

Chúng tôi đặt ra 3 câu hỏi nghiên cứu:
- **RQ1:** Việc kết hợp phân rã tình huống theo đồ thị Ontology (**C1**) với truy xuất lai có nhận thức thời gian (**C2**) cải thiện `Recall@K`, `Temporal Accuracy`, `Condition Coverage` và `Exception Coverage` đến mức nào so với Naive/Hybrid/Graph/Temporal RAG?
- **RQ2:** Cơ chế kiểm chứng Ma trận Điều kiện–Bằng chứng kèm Consistency Guard và Citation Post-Check (**C3**) nâng cao `Answer Accuracy` và triệt tiêu `Hallucinated Citation Rate` trên mô hình `Qwen3-4B` như thế nào?
- **RQ3:** Đóng góp định lượng riêng rẽ của từng thành phần (`C1`, `C2-Temporal`, `C2-Graph`, `C3-Verifier`, `C3-Corrective Loop`) trong nghiên cứu cắt bỏ (Ablation Study) là gì, và giới hạn còn tồn tại của LLM 4B nằm ở đâu?

### 1.3. 4 Đóng góp chính (Contributions)
- **C1:** Cơ chế *Graph-guided Condition & Exception Decomposition* ánh xạ câu hỏi tình huống vào đồ thị Ontology (`9 LegalEvent → 22 LegalCondition & 12 LegalException`) lọc theo hiệu lực thời gian.
- **C2:** Cơ chế *Hybrid Temporal Graph Retrieval* kết hợp Dense BGE-M3 + BM25 tokenizer pháp lý tiếng Việt + lọc lát cắt thời gian đơn/kép + đồ thị quan hệ sửa đổi/ngoại lệ.
- **C3:** Cơ chế *Condition-Evidence Matrix Verification*, *Corrective Retrieval Loop*, *Deterministic Legal Consistency Guard* và *Citation Post-Check*.
- **C4:** Kho ngữ liệu phiên bản hóa theo thời gian (`3,976` đơn vị pháp luật, `4,914` cạnh đồ thị trên Neo4j) cùng bộ đánh giá **VN-LaborTermination-CTBench-2026** (200 câu hỏi tình huống phân tầng 6 nhóm, 18 ca thiếu dữ kiện, 100% kiểm chứng trích dẫn gốc) và bộ đo 9 chỉ số chuẩn hóa.

---

## 2. Tổng quan Nghiên cứu (Related Work)

| Công trình / Hướng tiếp cận | Truy xuất Hybrid | Đồ thị Pháp lý | Hiệu lực Thời gian | Phân rã Điều kiện & Ngoại lệ | Kiểm chứng Nhất quán | Giới hạn chính còn tồn tại |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Naive / Hybrid RAG (BM25 + Dense + Rerank) | Có | Không | Không | Không | Không | Trích nhầm luật hết hiệu lực (`~22%` lỗi thời gian), bỏ sót ngoại lệ ẩn |
| Vietnamese Legal KG+RAG (DS Journals 2026) | Có | Có (tĩnh) | Không | Không | Không | Chưa quản lý chuỗi sửa đổi theo ngày hiệu lực & chưa kiểm chứng điều kiện |
| LegalGraphRAG (ACL 2026) | Có | Có | Hạn chế | Một phần | Trích dẫn | Thiết kế đa Agent chi phí cao; chưa đánh giá chuyên sâu ngoại lệ & thiếu dữ kiện |
| Cross-Lingual VN Labour QA (NLLP 2026) | Có | Không | Không | Không | Trích dẫn | Báo cáo rõ verifier chỉ giữ trích dẫn, chưa cải thiện tính đầy đủ điều kiện pháp lý |
| **CT-LegalRAG (Đề xuất của chúng tôi)** | **Có** | **Có (Temporal)** | **Có (Đơn & Kép)** | **Có (C1 Ontology)** | **Có (C3 Guard)** | Tập trung sâu pháp luật lao động VN 2026; đánh giá minh bạch cả ca thiếu dữ kiện |

---

## 3. Xây dựng Dữ liệu Pháp luật & Bộ Benchmark (Corpus & Benchmark)

### 3.1. Cơ sở dữ liệu văn bản pháp luật theo thời gian (Temporal Corpus)
Thu thập toàn văn **7 văn bản chính thức** từ `vanban.chinhphu.vn` (944/944 Điều, 0 Điều thiếu; sử dụng OCR tách kênh đỏ khử dấu mộc cho 2 file scan `145/2020/NĐ-CP` và `337/2025/NĐ-CP`):
- **Hiệu lực hiện hành (2026):** Bộ luật Lao động `45/2019/QH14` & văn bản hợp nhất `18/VBHN-VPQH` (tích hợp đủ 4 điểm sửa đổi năm 2026: Điều 59.2.a & 61.3 theo Luật `124/2025/QH15` từ `01/01/2026`; Điều 154.8a theo Luật `71/2025/QH15` từ `01/01/2026`; Điều 139.1 theo Luật Dân số `113/2025/QH15` từ `01/07/2026`), Nghị định `145/2020/NĐ-CP`, Luật Việc làm `74/2025/QH15` (`01/01/2026`), Nghị định `337/2025/NĐ-CP` (`01/01/2026`).
- **Mốc lịch sử đối chiếu thời gian:** Bộ luật Lao động `10/2012/QH13` (`2013-05-01` → `2020-12-31`), Luật Việc làm `38/2013/QH13` (`2015-01-01` → `2025-12-31`).

Toàn bộ văn bản được tách cấu trúc phân cấp thành **3,976 nút `:LegalUnit`** (gắn định danh phiên bản chuẩn `DOC:VERSION:ArtXX:ClY:Ptz`, kèm `effective_from`, `effective_to`) và nạp vào **Qdrant** (vector 1024 chiều `BAAI/bge-m3` + 6 payload index thời gian), **BM25** (tokenizer bảo toàn số hiệu luật, Điều/Khoản và thời hạn như `45_ngày`, `120_ngày`, `07_tháng`), và **Neo4j** (**4,026 nút** gồm 3,976 `:LegalUnit` + 50 nút Ontology; **4,914 cạnh** thuộc đủ 9 loại quan hệ `BELONGS_TO`, `HAS_CHILD`, `AMENDS`, `REPLACES`, `GUIDES`, `REFERENCES`, `EXCEPTION_OF`, `REQUIRES_CONDITION`, `HAS_EXCEPTION`, **0 cạnh treo**).

### 3.2. Bộ Benchmark `VN-LaborTermination-CTBench-2026`
Xây dựng thủ công có kiểm định **200 tình huống pháp luật lao động** (chia phân tầng `seed = 42` thành **`dev.jsonl`: 50 câu** cho phát triển/tinh chỉnh và **`test.jsonl`: 150 câu** đóng băng hoàn toàn cho đánh giá cuối cùng — 0% rò rỉ):
- **6 nhóm bài toán:** `Q1_lookup` (24), `Q2_condition` (40), `Q3_exception` (40), `Q4_multihop` (44), `Q5_temporal` (30), `Q6_compare` (22).
- **18 tình huống thiếu dữ kiện (`is_underspecified = true`):** 5 câu `dev`, 13 câu `test` có nhãn chuẩn `CONDITIONAL_NEED_INFO` để đo khả năng chống đoán liều.
- **Kiểm định chất lượng:** 100% `gold_citations` tồn tại trong `legal_units.jsonl` và 100% hợp lệ về hiệu lực tại `event_date` (và `comparison_date`).

---

## 4. Phương pháp Đề xuất: CT-LegalRAG

```mermaid
flowchart LR
    Q["User Query"] --> M1["Module 1: Query Understanding\n(Intent, Event, Dates, Facts)"]
    M1 --> M2["Module 2 (C1): Graph-guided\nCondition & Exception Decomposition"]
    M2 --> M3["Module 3 (C2): Hybrid Temporal\nGraph Retrieval (Dense+BM25+Neo4j)"]
    M3 --> M4["Module 4 (C3): Condition-Evidence Matrix\n+ Corrective Loop + Consistency Guard"]
    M4 -. "Evidence Missing (≤1 vòng)" .-> M3
    M4 --> M5["Module 5: Structured Synthesis\n+ Citation Post-Check"]
    M5 --> A["Verified Legal Answer\n(Verdict + Matrix + Valid Citations)"]
```

1. **Module 1 (`Query Understanding`):** Xác định vai trò `actor_role`, ý định câu hỏi `question_intent ∈ {COMPLIANCE_CHECK, FACTUAL_LOOKUP, TEMPORAL_COMPARISON}`, 1–2 sự kiện pháp lý chuẩn `legal_events`, và cặp mốc thời gian `(t_ev, t_cmp)` có xử lý mốc cận biên (ví dụ `"Ngày 28/06/2026 (trước mốc 01/07/2026)" → 2026-06-28`). Kiểm định trên `dev.jsonl` đạt **100.0%** độ chính xác lát cắt thời gian (50/50), **100.0%** tách 2 mốc Q6 (6/6), và **100.0%** phân loại ý định (50/50).
2. **Module 2 (`C1 — Graph-guided Condition Decomposition`):** Truy vấn Ontology Neo4j lấy toàn bộ tập điều kiện bắt buộc $C(e)$ và ngoại lệ tiềm ẩn $E(e)$, chỉ giữ các điều khoản `governed_by` thỏa điều kiện hiệu lực $\text{eff\_from}(u) \le t \le \text{eff\_to}(u)$, từ đó sinh truy vấn con (sub-queries) nhắm đích từng điều kiện & ngoại lệ ẩn.
3. **Module 3 (`C2 — Hybrid Temporal Graph Retrieval`):** Truy xuất song song Dense (`BGE-M3`) + Sparse (`BM25`) lọc theo lát cắt thời gian $t_{ev}$ (và lát cắt song song $t_{cmp}$ xen kẽ nếu là câu so sánh), trộn bằng RRF ($k=60$), nạp Ontology Seed Units, mở rộng đồ thị 1–2 hop có lọc hiệu lực, và rerank bằng `BAAI/bge-reranker-v2-m3` kèm bảo lưu slot cho điều kiện/ngoại lệ.
4. **Module 4 (`C3 — Condition & Exception Verification`):** Kiểm tra từng điều kiện và ngoại lệ trên bằng chứng truy xuất. Nếu điều kiện bắt buộc thiếu bằng chứng, kích hoạt tối đa 1 vòng **Corrective Retrieval Loop**. Cuối cùng, **Deterministic Consistency Guard** áp dụng quy tắc logic pháp lý chuẩn:
   - Nếu `intent ∈ {FACTUAL_LOOKUP, TEMPORAL_COMPARISON}` → `FACTUAL_EXPLANATION`.
   - Nếu $\exists e \in E: \text{effect}(e)=\text{prohibits\_termination} \land \text{status}(e)=\text{TRIGGERED\_VIOLATED}$ → `ILLEGAL`.
   - Nếu $\exists c \in C_{\text{mandatory}}: \text{status}(c)=\text{VIOLATED}$ (và không được miễn bởi ngoại lệ `TRIGGERED_WAIVED`) → `ILLEGAL`.
   - Nếu $\exists c \in C_{\text{mandatory}}: \text{status}(c)=\text{MISSING\_INFO}$ → `CONDITIONAL_NEED_INFO`.
   - Nếu toàn bộ điều kiện bắt buộc `SATISFIED` → `LEGAL`.
5. **Module 5 (`Structured Answer Generation & Citation Post-Check`):** Tổng hợp câu trả lời tiếng Việt có cấu trúc 5 phần, đồng thời hậu kiểm mọi `unit_id` trích dẫn (sửa lỗi gõ nhầm version tag như `v2019 → v2021`, loại bỏ hoàn toàn trích dẫn không nằm trong ngữ cảnh hoặc hết hiệu lực).

---

## 5. Thiết kế và Kết quả Thực nghiệm (Experiments & Results)

### 5.1. Thiết lập công bằng
Mọi hệ thống `M1–M5` và 5 biến thể Ablation đều dùng **cùng 1 LLM `Qwen/Qwen3-4B`** (`temperature = 0.0`, `seed = 42`, `enable_thinking = False`), cùng `BAAI/bge-m3`, cùng `BAAI/bge-reranker-v2-m3`, cùng corpus 3,976 đơn vị và cùng bộ chấm 9 chỉ số đã log đầy đủ **15/15 runs** lên MLflow. Kiểm định ý nghĩa thống kê dùng **Paired Bootstrap Resampling (`n = 10,000`, $\alpha = 0.05$, hai phía)**.

### 5.2. Kết quả chính (Main Table — `test.jsonl`, N = 150)

![Main Comparison M1-M5](figures/fig1_main_comparison.png)

| Hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Halluc. Cit ↓ | Cond. Cov | Exc. Cov | Answer Acc | Faithful |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1_naive_rag | 54.2% | 62.4% | 0.594 | 77.7% | 46.4% | 1.8% | 78.6% | 70.2% | 53.7% | 78.4% |
| M2_hybrid_rag | 63.9% | 74.1% | 0.663 | 77.3% | 54.9% | 0.8% | 80.2% | 81.6% | 53.7% | 82.5% |
| M3_graph_rag | 64.4% | 75.3% | 0.662 | 77.9% | 54.8% | 0.7% | 78.6% | 76.3% | 53.3% | 83.3% |
| M4_temporal_rag | 70.6% | 79.9% | 0.826 | 99.0% | 64.0% | 0.9% | 83.7% | 81.6% | 54.3% | **83.7%** |
| **M5_ct_legalrag** | **76.7%** `***` | **84.3%** | **0.841** | **99.4%** | **64.3%** | **0.0%** | **94.6%** `***` | **90.3%** | **64.0%** | 80.5% |

- **Trả lời RQ1 & RQ2:** Dù `M4_temporal_rag` đã đạt 99.0% Temporal Accuracy, `Answer Accuracy` của cả 4 baseline `M1–M4` đều chạm trần ở 53.3%–54.3%. **M5 CT-LegalRAG** phá vỡ trần này lên **64.0%** trên `test` (+9.7% so với M4) và **71.0%** trên `dev` (+23.0% so với M4), dẫn đầu **8/9 chỉ số** với độ tin cậy thống kê $p < 0.001$ ở `Recall@5` (+6.1% vs M4, +22.5% vs M1) và `Condition Coverage` (+10.9% vs M4, +16.0% vs M1), đồng thời triệt tiêu tuyệt đối bịa trích dẫn (`0.0%`).

### 5.3. Nghiên cứu cắt bỏ (Ablation Study — Trả lời RQ3)

![Ablation Impact](figures/fig2_ablation_impact.png)

| Biến thể Ablation (`test.jsonl`, N = 150) | Recall@5 | Temporal Acc | Cond. Cov | Exc. Cov | Answer Acc | Faithful | Nhận định đóng góp |
|---|---:|---:|---:|---:|---:|---:|---|
| **M5_ct_legalrag (Full)** | **76.7%** | **99.4%** | **94.6%** | **90.3%** | **64.0%** | 80.5% | Hệ thống đầy đủ |
| `w/o Verifier & Guard (C3)` | 76.7% | 99.7% | 86.7% `**` | 75.4% `**` | **54.3%** (-9.7%) | 85.6% | C3 là động lực mạnh nhất cho suy luận & ngoại lệ |
| `w/o Condition Decomp. (C1)` | 76.1% | 99.3% | 92.6% | 82.5% | **58.0%** (-6.0%) | 83.2% | C1 giúp tăng +6.0% Answer Acc & +7.8% Exc. Cov |
| `w/o Temporal Filter (C2)` | **68.7%** | **86.6%** | 95.8% | 93.9% | 63.3% (-0.7%) | 78.4% | C2 Temporal bảo vệ +12.8% Temporal & +8.0% R@5 |
| `w/o Corrective Loop (C3)` | 76.7% | 99.4% | 94.4% | 90.3% | 64.0% (+0.0%) | **78.1%** | Corrective Loop cải thiện +2.4% Faithfulness |
| `w/o 1-2 Hop Graph (C2)` | 76.9% | 99.5% | 94.6% | 90.3% | 64.7% (+0.7%) | 80.2% | Ontology Seed của C1 đã phủ trực tiếp cạnh trọng tâm |

### 5.4. Phân tích theo 6 nhóm câu hỏi & 3 vai trò chủ thể

![Category and Role Breakdown](figures/fig3_category_and_role.png)

- `Q1_lookup`: M1–M4 đạt `0.0%` (gán nhầm `LEGAL`) → **M5 đạt `97.2%`**.
- `Q5_temporal`: M4 đạt `47.8%` → **M5 đạt `78.3%` (+30.5%)**.
- `Q6_compare`: `Recall@5` nhảy từ `46.9%` (M4) lên **`86.5%` (M5, +39.6%)**.
- `Q4_multihop`: `Condition Coverage` tăng từ `55.1% → 86.4%` (+31.3%), `Exception Coverage` tăng từ `52.8% → 80.6%` (+27.8%).
- **Cả 3 vai trò chủ thể đều cải thiện:** `employee` (+12.3%), `employer` (+3.8% Answer Acc & **+19.3%** Exception Coverage), `both` (+34.6%).

### 5.5. Thực nghiệm Đánh giá & So sánh 4 Chiến lược Chunking (Kaggle GPU)

Để kiểm chứng cơ sở khoa học của lựa chọn **Hierarchical Legal Chunking (Điều → Khoản → Điểm + `context_header`)**, chúng tôi chạy thực nghiệm đối chứng trực tiếp 4 chiến lược chunk trên cùng 7 văn bản luật (728 Điều) bằng cùng `BAAI/bge-m3` + `Legal BM25` + `Temporal Filter` + `BAAI/bge-reranker-v2-m3` trên `test.jsonl` (N = 150):

![Chunking Strategy Comparison](figures/fig4_chunking_comparison.png)

| Chiến lược Chunking (`Hybrid + Temporal + Rerank`, N=150) | Số chunks | Toàn vẹn biên (Boundary) | Độ dài Top-5 (ký tự) | Article R@5 | **Exact Clause/Point R@5** | Temporal Acc |
|---|---:|---:|---:|---:|---:|---:|
| `C1_fixed_512` (512 ký tự, overlap 64) | 1,845 | 0.0% | 2,555 | 77.5% | 0.0% | 99.7% |
| `C2_fixed_1024` (1,024 ký tự, overlap 128) | 924 | 0.0% | 5,099 | **84.0%** | 0.0% | 99.7% |
| `C3_article_only` (chỉ cắt cấp Điều) | 728 | **100.0%** | **10,105** *(gấp 1.82×)* | 82.3% | 3.9% | 99.7% |
| **`C4_hierarchical_ct` (Điều–Khoản–Điểm — CT-LegalRAG)** | **3,976** | **100.0%** | **5,540** *(-45.2% vs Điều)* | 73.2% *(76.7% khi có C1+Graph)* | **74.7%** `***` | **99.7%** |

**3 kết luận định lượng về Chunking:**
1. **Fixed-size (`C1`, `C2`) phá vỡ cấu trúc luật (`Boundary Integrity = 0.0%`):** Dù `C2_fixed_1024` đạt `Article R@5 = 84.0%` do 1 cửa sổ 1,024 ký tự thường trùm ngang 2–3 Điều liền kề, phương pháp này không thể định vị trích dẫn chính xác ở cấp Khoản/Điểm (`Exact R@5 = 0.0%`) và không gắn được cạnh đồ thị sửa đổi `AMENDS` / ngoại lệ `EXCEPTION_OF` chi tiết (VD: chỉ sửa *Khoản 1 Điều 139* hoặc *Điểm a Khoản 2 Điều 59*).
2. **Article-only (`C3`) phình ngữ cảnh gấp 1.82 lần (`10,105` ký tự ở Top-5):** Gây nhiễu mạnh và vượt giới hạn cửa sổ context `6,144` token của `Qwen3-4B` khi truy xuất Top-8/Top-10, đồng thời chỉ định vị chính xác `3.9%` trích dẫn cấp Khoản/Điểm.
3. **Hierarchical Legal Chunking (`C4`) tối ưu cho suy luận kiểm chứng:** Bảo toàn **100.0% biên pháp lý**, đạt **`Exact Clause/Point R@5 = 74.7%`** ($p < 0.0001$ so với cả 3 chiến lược kia), cắt giảm **45.2%** độ dài ngữ cảnh so với cắt cấp Điều, và độ phủ cấp Điều được bổ trợ trực tiếp lên `76.7%` / `84.3%` (R@5/R@10) khi kết hợp với C1 Ontology Seed & C2 Graph Expansion trong `M5`.

### 5.6. Chuẩn hóa Đánh giá Con người Mù (P5.4 / P10.1) & Đánh giá Ngoài phân phối V2 (`OOD-50`)

- **Đánh giá Con người Mù (Blinded A/B):** Đã xuất 30 ca lấy mẫu phân tầng (`seed=42`, `M4_temporal_rag` vs `M5_ct_legalrag`) thành 2 phiếu chấm độc lập ẩn cột giải mã tại [`human_eval_rater_1_blind.csv`](../experiments/results/human_eval_rater_1_blind.csv) và [`human_eval_rater_2_blind.csv`](../experiments/results/human_eval_rater_2_blind.csv), kèm script tính **Cohen's Kappa** & tương quan **Spearman ρ** tại [`scripts/compute_human_eval.py`](../scripts/compute_human_eval.py) và báo cáo tổng hợp [`human_eval_summary.md`](../experiments/results/human_eval_summary.md) *(trạng thái: sẵn sàng chờ chuyên gia/người chấm độc lập điền điểm)*.
- **Khái quát hóa trên bộ Ngoài phân phối `OOD-50` (Phase 10 — Corpus v2 14 văn bản, N = 50):** Khi mở rộng ra 14 văn bản và kết hợp Hybrid Semantic (`gemini-embedding-2` + BM25 + Legal Graph) cùng `gemini-3.5-flash-lite`, hệ thống đạt **`Recall@5 = 77.7%`**, **`Recall@10 = 90.3%`**, **`Temporal Accuracy = 100.0%`**, **`Citation F1 = 74.4%`**, **`Condition Coverage = 100.0%`**, **`Answer Accuracy = 86.0%`** và giữ vững **`Hallucinated Citation = 0.0%`** (xem chi tiết tại [`docs/11_v2_ood_and_cross_llm_eval.md`](11_v2_ood_and_cross_llm_eval.md)).

---

## 6. Thảo luận, Hạn chế & Đạo đức AI Pháp lý (Discussion & Limitations)

1. **Đánh đổi quá nhạy ngoại lệ trên mô hình 4B (`Q2_condition`: 53.3% vs 80.0% ở M4):** Khi liệt kê toàn bộ ngoại lệ bảo vệ, `Qwen3-4B` thỉnh thoảng gắn nhầm `TRIGGERED_VIOLATED` cho trường hợp vốn được loại trừ (ví dụ NLĐ ốm đau *vượt quá* ngưỡng Điều 36.1.b được phép chấm dứt chứ không bị Điều 37.1 cấm).
2. **Giới hạn khước từ phán quyết trên câu thiếu dữ kiện (`Underspecified = 15.4%`):** Dù M5 nâng độ phủ điều kiện lên 91.0% và ngoại lệ lên 88.9% trên nhóm thiếu dữ kiện, LLM 4B không huấn luyện chuyên biệt vẫn có xu hướng tự giả định dữ kiện thay vì gán `MISSING_INFO`. Fine-tuning một bộ LoRA Verifier chuyên dụng trên dữ liệu đối chứng hoặc nâng cấp Verifier lên mô hình 14B/32B là hướng phát triển trực tiếp đầy triển vọng.
3. **Đạo đức và An toàn AI Pháp lý:** Mọi kết quả từ ứng dụng demo CT-LegalRAG đều kèm cảnh báo miễn trừ trách nhiệm rõ ràng, hiển thị minh bạch toàn văn điều khoản kèm thời hạn hiệu lực để người dùng tự đối chiếu thay vì tin tưởng mù quáng vào kết luận hộp đen.

---

## 7. Kết luận (Conclusion)

Nghiên cứu đã xây dựng và chứng minh thực nghiệm toàn diện hệ thống **CT-LegalRAG** cho pháp luật lao động Việt Nam cập nhật mốc năm 2026. Kết quả đối chứng công bằng trên `Qwen3-4B`, nghiên cứu cắt bỏ 6 biến thể, kiểm định thống kê Paired Bootstrap (`n=10,000`) và sản phẩm demo kiểm chứng trực quan (FastAPI + React/TypeScript) khẳng định rằng việc kết hợp **phân rã điều kiện/ngoại lệ theo Ontology (C1)**, **truy xuất đồ thị thời gian (C2)** và **kiểm chứng nhất quán + hậu kiểm trích dẫn (C3)** là hướng đi thiết thực, minh bạch và hiệu quả cao cho bài toán AI pháp lý tại Việt Nam.

---

## Tài liệu tham khảo chính (Selected References)
Xem đầy đủ danh mục BibTeX tại [`docs/literature/references.bib`](literature/references.bib) và tổng quan 38 công trình tại [`docs/02_literature_review.md`](02_literature_review.md), bao gồm:
- *Cross-Lingual Legal QA for Vietnamese Labour Law: Retrieval, Translation, and Verifier-Guided Correction* (NLLP 2026).
- *LegalGraphRAG: Multi-Agent Graph Retrieval and Verification for Statutory Reasoning* (ACL 2026).
- *Knowledge Graph Enhanced RAG for Vietnamese Legal Question Answering* (DS Journals 2026).
- Bộ luật Lao động `45/2019/QH14` & Văn bản hợp nhất `18/VBHN-VPQH` (2026); Nghị định `145/2020/NĐ-CP`; Luật Việc làm `74/2025/QH15`; Nghị định `337/2025/NĐ-CP`.
