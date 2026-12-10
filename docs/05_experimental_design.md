# 05. Thiết kế Thực nghiệm (Experimental Design)

> **Nguyên tắc vàng:** Mọi mô hình M1–M5 và các biến thể Ablation đều dùng chung **một corpus**, **một LLM (`Qwen3-4B`, `temperature = 0.0`)**, **một bộ embedding (`BGE-M3`)**, và chỉ chạy đánh giá chính thức trên tập `test.jsonl` sau khi đã đóng băng cấu hình trên `dev.jsonl`.

---

## 1. Hệ thống Đối chứng (Baselines M1–M4 vs Proposed M5)

| ID | Tên hệ thống | Dense (BGE-M3) | Sparse (BM25) + Rerank | Legal Graph (Neo4j) | Temporal Filter (`t`) | Condition Decomp (C1) | Condition Verifier (C3) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **M1** | Naive RAG | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **M2** | Hybrid RAG | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| **M3** | Static GraphRAG | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| **M4** | Temporal GraphRAG | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| **M5** | **CT-LegalRAG (Đề xuất)** | **✅** | **✅** | **✅** | **✅** | **✅** | **✅** |

---

## 2. Thiết kế Ablation Study (Chứng minh từng đóng góp của M5)

| Mã biến thể | Thành phần bị gỡ bỏ | Mục đích kiểm chứng |
|---|---|---|
| **M5-Full** | Không gỡ bỏ | Đường chuẩn đầy đủ của phương pháp đề xuất |
| **M5-noDecomp** | Bỏ Module 2 (Condition Decomposition — C1) | Đo tác động của việc phân rã câu hỏi thành điều kiện & ngoại lệ |
| **M5-noTemp** | Bỏ Temporal Filter trên Qdrant & Neo4j | Đo tác động của yếu tố nhận thức thời gian (C2) |
| **M5-noGraph** | Bỏ Neo4j Graph Expansion (chỉ giữ Hybrid Temporal) | Đo tác động của đồ thị quan hệ (`GUIDES`, `EXCEPTION_OF`, `AMENDS`) |
| **M5-noVerify** | Bỏ Module 4 (Condition Verifier & Consistency Guard — C3) | Đo tác động của bước kiểm chứng điều kiện/ngoại lệ trước khi sinh |
| **M5-noCorrective** | Bỏ vòng truy xuất bổ sung (Corrective Retrieval Loop) | Đo giá trị tăng thêm so với độ trễ của vòng truy xuất thứ 2 |

---

## 3. Phân nhóm Câu hỏi Kiểm thử (Benchmark Taxonomy)

Mục tiêu **180–240 câu hỏi** (cân bằng góc nhìn **NLĐ** và **NSDLĐ**), chia 25% `dev.jsonl` và 75% `test.jsonl` (stratified split):

| Mã nhóm | Nhóm câu hỏi | Tỷ trọng dự kiến | Mục tiêu kiểm tra |
|---|---|---:|---|
| `Q1_lookup` | Tra cứu quy định đơn giản | ~12% | Kiểm tra hệ thống không bị suy giảm trên câu dễ |
| `Q2_condition` | Điều kiện pháp lý bắt buộc | ~20% | Kiểm tra độ bao phủ đầy đủ các điều kiện bắt buộc |
| `Q3_exception` | Ngoại lệ & bảo vệ đặc biệt | ~20% | Kiểm tra phát hiện Điều 37, miễn báo trước, bảo vệ thai sản/ốm đau |
| `Q4_multihop` | Tình huống suy luận đa điều khoản | ~22% | Kết hợp nhiều điều BLLĐ + NĐ 145/2020 (+ câu hỏi thiếu dữ kiện) |
| `Q5_temporal` | Hiệu lực tại mốc thời gian `t` | ~15% | Trả lời đúng văn bản hiệu lực tại ngày `t` (trước/sau `01/01/2026`, `01/07/2026`) |
| `Q6_compare` | So sánh quy định trước–sau sửa đổi | ~11% | Đối chiếu chính xác thay đổi giữa 2 mốc thời gian |

---

## 4. Định nghĩa Chính xác 9 Chỉ số Đánh giá

### 4.1. Nhóm Truy xuất (Retrieval)
1. **Recall@K** ($K \in \{5, 10\}$):
   $$\text{Recall@K} = \frac{|R_K \cap G|}{|G|}$$
   trong đó $R_K$ là tập ID điều khoản top-$K$ truy xuất được (so khớp chuẩn hóa ở cả mức `Article` và mức `Article+Version`), $G$ là tập `gold_citations`.
2. **MRR (Mean Reciprocal Rank):** Trung bình nghịch đảo hạng của điều khoản đúng đầu tiên trong $R_K$.

### 4.2. Nhóm Thời gian & Trích dẫn (Temporal & Citation)
3. **Temporal Accuracy:** Tỷ lệ mẫu (đặc biệt trên `Q5_temporal` và `Q6_compare`) mà **toàn bộ căn cứ pháp lý được trích dẫn đều có hiệu lực tại `event_date`** và kết luận áp dụng đúng phiên bản luật.
4. **Citation Accuracy (Precision / Recall / F1 + Hallucination Rate):** Trích xuất tự động tất cả số hiệu văn bản/điều/khoản trong câu trả lời và đối chiếu với `gold_citations` + đối chiếu với toàn bộ corpus để đo tỷ lệ trích dẫn không tồn tại (hallucinated citation).

### 4.3. Nhóm Bao phủ Điều kiện & Ngoại lệ (Đóng góp đo lường trọng tâm)
5. **Condition Coverage (CC):**
   Với mỗi câu hỏi $i$ có tập điều kiện bắt buộc chuẩn $C_i^* = \{c_1, \dots, c_m\}$:
   $$\text{CC}_i = \frac{1}{|C_i^*|} \sum_{c \in C_i^*} \mathbb{I}(\text{điều kiện } c \text{ được đề cập và đối chiếu đúng trạng thái trong câu trả lời})$$
   - *Cách chấm tự động:* Dùng Rubric-based Evaluator tách từng điều kiện $c \in C_i^*$ để chấm nhị phân (0/1) dựa trên định nghĩa điều kiện và ground truth, sau đó hiệu chuẩn độ tương quan với Human Evaluation!
6. **Exception Coverage (EC):**
   Tương tự trên tập ngoại lệ áp dụng $E_i^*$ (chỉ tính trên các câu có $|E_i^*| > 0$):
   $$\text{EC}_i = \frac{1}{|E_i^*|} \sum_{e \in E_i^*} \mathbb{I}(\text{ngoại lệ } e \text{ được phát hiện và phản ánh đúng trong kết luận})$$

### 4.4. Nhóm Chất lượng Câu trả lời & Hiệu năng
7. **Answer Accuracy:** Độ chính xác của kết luận pháp lý chuẩn hóa (`LEGAL`, `ILLEGAL`, `CONDITIONAL_NEED_INFO`, `FACTUAL_CORRECT`) so với `gold_verdict`.
8. **Faithfulness:** Tỷ lệ các mệnh đề pháp lý trong câu trả lời được hậu thuẫn hoàn toàn bởi tập bằng chứng truy xuất (đo qua RAGAS / DeepEval Faithfulness).
9. **Latency & Token Cost:** Thời gian phản hồi trung bình (mean, p50, p95 tính bằng giây) và số token đầu vào/đầu ra trung bình trên mỗi câu hỏi.

---

## 5. Kiểm định Thống kê & Đánh giá của Con người (Human Evaluation)

1. **Kiểm định thống kê:** Dùng **Paired Bootstrap Resampling** ($B = 10{,}000$, $\alpha = 0.05$) cho các chỉ số liên tục (`Condition Coverage`, `Exception Coverage`, `Recall@K`, `Citation F1`) và **McNemar's test** cho chỉ số nhị phân (`Answer Accuracy`, `Temporal Accuracy`) khi so sánh M5 với từng baseline M1–M4.
2. **Human Evaluation:**
   - Lấy mẫu phân tầng 50 câu từ `test.jsonl`, ẩn danh mô hình (Blind A/B giữa Baseline mạnh nhất và M5).
   - Chấm theo 4 tiêu chí: *Đúng pháp lý (0–2)*, *Đủ điều kiện (0–2)*, *Đủ ngoại lệ (0–2)*, *Đúng hiệu lực & trích dẫn (0–2)*.
   - Đo đồng thuận giữa người chấm (Cohen's Kappa) và tương quan Spearman giữa điểm chấm tự động `Condition Coverage` với điểm người chấm.
