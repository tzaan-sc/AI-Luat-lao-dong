# 05. Thiết kế Thực nghiệm (Experimental Design)

> **Trạng thái:** Đã chốt tại Gate 1 (`P1.6`) — khóa cứng giao thức đánh giá trước khi bước sang Phase 2–5.  
> **Nguyên tắc vàng:** Mọi hệ thống **M1–M5** và toàn bộ biến thể **Ablation** đều dùng chung **một corpus**, **một LLM (`Qwen/Qwen3-4B`, `temperature = 0.0`, `seed = 42`)**, **một bộ embedding (`BAAI/bge-m3`)**, và chỉ chạy đánh giá cuối trên `test.jsonl` sau khi đã đóng băng toàn bộ prompt/hyperparameters trên `dev.jsonl`.

---

## 1. Hệ thống Đối chứng (Baselines M1–M4 vs Proposed M5)

| ID | Tên hệ thống | Dense (`BGE-M3`) | BM25 (`Underthesea`) + `BGE-Reranker` | Legal Graph (Neo4j) | Temporal Filter (`t`) | Condition Decomp (C1) | Condition Verifier + Guard (C3) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **M1** | Naive RAG | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **M2** | Hybrid RAG | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| **M3** | Static GraphRAG *(tương đương nhóm `P03`/`P15`)* | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| **M4** | Temporal GraphRAG *(tương đương `P21` áp cho luật VN)* | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| **M5** | **CT-LegalRAG (Đề xuất)** | **✅** | **✅** | **✅** | **✅** | **✅** | **✅** |

---

## 2. Thiết kế Ablation Study (Cô lập tác động từng thành phần của M5)

| Mã biến thể | Thành phần bị gỡ bỏ | Giả thuyết kiểm chứng |
|---|---|---|
| **M5-Full** | Không gỡ bỏ | Đường chuẩn đầy đủ của CT-LegalRAG |
| **M5-noDecomp** | Bỏ Module 2 (Graph-guided Condition Decomposition — C1) | Đo đóng góp của C1 lên `Recall@K` đa điều khoản và `Condition Coverage` |
| **M5-PromptDecomp** | Thay Graph-guided bằng Prompt-only Decomposition | Đo giá trị thực sự của khung tri thức đồ thị trên LLM nhỏ 4B |
| **M5-noTemp** | Bỏ Temporal Filter trên Qdrant & Neo4j | Đo đóng góp của yếu tố thời gian lên `Temporal Accuracy` (nhóm `Q5`, `Q6`) |
| **M5-noGraph** | Bỏ Neo4j Graph Expansion (chỉ giữ Hybrid Temporal) | Đo đóng góp của các cạnh `GUIDES`, `EXCEPTION_OF`, `AMENDS` |
| **M5-noVerify** | Bỏ Module 4 (Condition–Evidence Matrix & Consistency Guard — C3) | Đo đóng góp của C3 lên `Exception Coverage`, `Answer Accuracy`, câu thiếu dữ kiện |
| **M5-noCorrective** | Bỏ vòng truy xuất bổ sung (Corrective Loop) | Đo đánh đổi Accuracy vs Latency của vòng truy xuất thứ 2 |

---

## 3. Phân nhóm Câu hỏi Kiểm thử (Benchmark Taxonomy)

Mục tiêu **180–240 câu hỏi** (tỷ lệ cân bằng ~50% NLĐ / ~50% NSDLĐ & cả hai), chia phân tầng **25% `dev.jsonl`** (~50 câu) và **75% `test.jsonl`** (~150 câu, khóa kín):

| Mã nhóm | Nhóm câu hỏi | Tỷ trọng | Trọng tâm đánh giá |
|---|---|---:|---|
| `Q1_lookup` | Tra cứu quy định đơn giản | ~12% | Kiểm tra CT-LegalRAG không làm giảm hiệu năng câu đơn giản |
| `Q2_condition` | Điều kiện pháp lý bắt buộc | ~20% | Kiểm tra `Condition Coverage` (căn cứ, thời hạn báo trước, thủ tục, trợ cấp) |
| `Q3_exception` | Ngoại lệ & bảo vệ đặc biệt | ~20% | Kiểm tra `Exception Coverage` (Điều 37: mang thai, nuôi con <12 tháng, ốm đau; miễn báo trước Điều 35.2; loại trừ trợ cấp) |
| `Q4_multihop` | Tình huống suy luận đa điều khoản *(gồm ~15–20 câu `is_underspecified = true`)* | ~22% | Kết hợp nhiều điều BLLĐ + NĐ 145/2020 + kiểm tra abstention (`CONDITIONAL_NEED_INFO`) |
| `Q5_temporal` | Hiệu lực tại mốc thời gian `t` | ~15% | Kiểm tra 4 mốc chuyển giao: `01/01/2026` (Luật 74/2025, NĐ 337/2025), `01/07/2026` (Điều 139 — 7 tháng thai sản), `01/01/2021` |
| `Q6_compare` | So sánh quy định trước–sau sửa đổi | ~11% | Đối chiếu chính xác 2 lát cắt thời gian $[t_1, t_2]$ |

---

## 4. Định nghĩa Hình thức & Giao thức Chấm 9 Chỉ số Đánh giá

### 4.1. Nhóm Truy xuất (Retrieval — Xác định hoàn toàn / Deterministic)
1. **Recall@K** ($K \in \{5, 10\}$):
   $$\text{Recall@K} = \frac{|R_K \cap G|}{|G|}$$
   Đo ở 2 mức: `Article-level` (khớp số hiệu văn bản + điều) và `Versioned-Unit-level` (khớp cả `version_tag` hiệu lực).
2. **MRR (Mean Reciprocal Rank):** Trung bình $\frac{1}{\text{rank}_i}$ của căn cứ đúng đầu tiên trong $R_K$.

### 4.2. Nhóm Thời gian & Trích dẫn (Temporal & Citation — Xác định hoàn toàn)
3. **Temporal Accuracy (TA):**
   $$\text{TA} = \frac{1}{N_{\text{temp}}} \sum_{i=1}^{N_{\text{temp}}} \mathbb{I}\Bigl(\forall u \in \hat{U}_i:\, \text{Valid}(u, t_i) \;\land\; \hat{v}_i = v_i^*\Bigr)$$
   Đo cả tỷ lệ *dẫn đúng phiên bản luật còn hiệu lực tại $t_i$* lẫn *đúng kết luận áp dụng theo mốc thời gian đó*.
4. **Citation Precision / Recall / F1 & Hallucination Rate:** Trích xuất tự động bằng regex tất cả số hiệu Văn bản/Điều/Khoản trong câu trả lời sinh ra, chuẩn hóa về `unit_id`, tính Precision/Recall/F1 so với `gold_citations` và tỷ lệ trích dẫn không tồn tại trong corpus (`Citation Hallucination Rate`).

### 4.3. Nhóm Bao phủ Điều kiện & Ngoại lệ (Đóng góp đo lường trọng tâm)
5. **Condition Coverage (CC):**
   Với câu $i$ có tập điều kiện bắt buộc chuẩn $C_i^* = \{c_1, \dots, c_m\}$ ($m \ge 1$):
   $$\text{CC}_i = \frac{1}{|C_i^*|} \sum_{c \in C_i^*} \mathbb{I}\bigl(\text{Mentioned}(c) \;\land\; \text{CorrectStatus}(c)\bigr)$$
6. **Exception Coverage (EC):**
   Với câu $i$ có tập ngoại lệ áp dụng $E_i^*$ ($|E_i^*| \ge 1$):
   $$\text{EC}_i = \frac{1}{|E_i^*|} \sum_{e \in E_i^*} \mathbb{I}\bigl(\text{Detected}(e) \;\land\; \text{ReflectedInConclusion}(e)\bigr)$$

- **Giao thức chấm CC & EC (Tránh thiên lệch tự chấm):**
  - **Không** dùng chính `Qwen3-4B` hay prompt của M5 để chấm.
  - Dùng **Rubric-based Atomic Evaluator** tách từng item $c \in C_i^*$ và $e \in E_i^*$ thành câu kiểm tra nhị phân độc lập `(0/1)` đối chiếu trên văn bản câu trả lời cuối cùng (ẩn danh hệ thống tạo ra câu trả lời).
  - **Hiệu chuẩn bắt buộc:** Tính tương quan Spearman/Cohen's Kappa giữa Rubric Evaluator và Human Evaluation trên tập con 50 câu (mục tiêu $\kappa \ge 0.75$) và báo cáo công khai cả 2 bảng điểm!

> **Ví dụ minh họa tính điểm (`SAMPLE_001`):**  
> Công ty báo trước đủ 45 ngày, có lý do Điều 36, nhưng NLĐ nữ đang nuôi con 8 tháng tuổi. Ground truth: $C^* = \{C_{\text{ground}}, C_{\text{notice}}\}$, $E^* = \{E_{\text{child}<12\text{m}}\}$, `gold_verdict = ILLEGAL`.  
> - Nếu Baseline M2 xét đủ $C_{\text{ground}}, C_{\text{notice}}$ nhưng quên Điều 37 và phán `LEGAL` $\implies$ `CC = 1.0`, **`EC = 0.0`**, **`Answer Accuracy = 0`**.  
> - Nếu M5 xét đủ cả 2 điều kiện + phát hiện vi phạm Điều 37 và phán `ILLEGAL` $\implies$ `CC = 1.0`, **`EC = 1.0`**, **`Answer Accuracy = 1`**.

### 4.4. Nhóm Chất lượng Tổng thể & Hiệu năng
7. **Answer Accuracy:** Tỷ lệ khớp chính xác kết luận chuẩn hóa (`LEGAL`, `ILLEGAL`, `CONDITIONAL_NEED_INFO`, `FACTUAL_EXPLANATION`) so với `gold_verdict` — báo cáo riêng cả **Underspecified Abstention Accuracy** trên nhóm câu thiếu dữ kiện.
8. **Faithfulness:** Đo qua `RAGAS` (`P35`) / `DeepEval` kiểm tra tỷ lệ mệnh đề được hậu thuẫn bởi ngữ cảnh truy xuất.
9. **Latency & Token Cost:** Trung bình, trung vị (`p50`), phân vị 95 (`p95`) độ trễ (giây/câu) và số token input/output chia tách theo từng module M1→M5.

---

## 5. Kiểm định Thống kê & Giao thức Human Evaluation

1. **Kiểm định ý nghĩa thống kê:**
   - **Paired Bootstrap Resampling** ($B = 10{,}000$, $\alpha = 0.05$, báo cáo khoảng tin cậy 95% và $p$-value) cho các chỉ số liên tục (`Recall@K`, `MRR`, `Citation F1`, `Condition Coverage`, `Exception Coverage`, `Faithfulness`).
   - **McNemar's test** ($\alpha = 0.05$) cho các chỉ số nhị phân (`Answer Accuracy`, `Temporal Accuracy`) giữa **M5** và từng baseline **M1–M4**.
2. **Đánh giá của Con người (Blind Human Evaluation):**
   - Chọn mẫu phân tầng **50 câu** từ `test.jsonl` (ưu tiên `Q2`, `Q3`, `Q4`, `Q5`, `Q6`).
   - Ẩn danh hoàn toàn nguồn sinh câu trả lời (Blind A/B giữa Baseline mạnh nhất — M3 hoặc M4 — và M5).
   - Thang chấm 4 tiêu chí (mỗi tiêu chí 0–2 điểm): *(1) Đúng pháp lý*, *(2) Đủ điều kiện bắt buộc*, *(3) Phát hiện ngoại lệ & xử lý thiếu dữ kiện*, *(4) Đúng hiệu lực thời gian & trích dẫn*.
   - Đo đồng thuận giữa người chấm (**Cohen's Kappa**) và tương quan với bộ chấm tự động `CC`/`EC`.
