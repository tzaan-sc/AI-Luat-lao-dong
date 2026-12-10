# 04. Câu hỏi Nghiên cứu & Phương pháp Đề xuất (CT-LegalRAG)

> **Trạng thái:** Khung thiết kế ban đầu — tinh chỉnh sau khi hoàn tất Phase 1 (Literature Review).

---

## 1. Câu hỏi Nghiên cứu (Research Questions) & Giả thuyết (Hypotheses)

| Mã | Câu hỏi Nghiên cứu (RQ) | Giả thuyết (H) | Đóng góp tương ứng |
|---|---|---|---|
| **RQ1** | Việc phân rã câu hỏi tình huống thành tập **điều kiện pháp lý bắt buộc và ngoại lệ tiềm năng** trước khi truy xuất có giúp cải thiện khả năng thu hồi đầy đủ căn cứ và tăng `Condition Coverage` so với truy xuất trực tiếp hay không? | **H1:** Phân rã điều kiện có hướng dẫn từ đồ thị (Graph-guided Condition Decomposition) tăng đáng kể `Recall@K` đa điều khoản và `Condition Coverage` trên các tình huống phức tạp. | **C1** |
| **RQ2** | Việc tích hợp **bộ lọc hiệu lực theo thời gian** trực tiếp trên cả chỉ mục lai (Vector + BM25) và cạnh của Đồ thị Tri thức Pháp luật có giải quyết được lỗi nhầm lẫn phiên bản văn bản tại thời điểm `event_date` hay không? | **H2:** Hybrid Temporal Graph Retrieval nâng `Temporal Accuracy` vượt trội so với Hybrid RAG và Static GraphRAG trên nhóm câu hỏi hiệu lực và so sánh trước–sau sửa đổi (mốc 2026). | **C2** |
| **RQ3** | Cơ chế **kiểm chứng Condition–Evidence Matrix kết hợp vòng truy xuất bổ sung (Corrective Retrieval)** có làm giảm lỗi bỏ sót ngoại lệ, giảm bịa trích dẫn và nâng `Answer Accuracy` ngay cả trên mô hình ngôn ngữ nhỏ (`Qwen3-4B`) hay không? | **H3:** Bước kiểm chứng cấu trúc điều kiện/ngoại lệ + Consistency Guard cải thiện rõ rệt `Exception Coverage`, `Citation F1` và `Faithfulness`, đặc biệt ở câu hỏi có ngoại lệ ẩn và câu hỏi thiếu dữ kiện. | **C3** |
| **RQ4** | Sự đánh đổi (trade-off) giữa **độ chính xác pháp lý** và **độ trễ / chi phí tính toán** của CT-LegalRAG so với các baseline (M1–M4) là như thế nào? | **H4:** Dù độ trễ tăng có kiểm soát do thêm bước phân rã & kiểm chứng, mức tăng `Condition Coverage`, `Exception Coverage` và `Answer Accuracy` mang ý nghĩa thống kê ($p < 0.05$) và đủ khả thi cho ứng dụng thực tế. | Tổng thể + **C4** |

---

## 2. Kiến trúc Tổng thể CT-LegalRAG

```mermaid
flowchart TD
    Q["User Query + Optional Role & Event Date"] --> M1["1. Query Understanding\n(Actor, Legal Event, Event Date, Facts)"]
    M1 --> M2["2. Legal Condition & Exception Extraction (C1)\n(Required Conditions, Potential Exceptions, Sub-queries)"]
    M2 --> M3["3. Hybrid Temporal Graph Retrieval (C2)\nQdrant (BGE-M3) + BM25 (Underthesea)\n+ Temporal Filter(t) + Neo4j Graph Traversal(t)\n+ BGE Reranker"]
    M3 --> M4["4. Condition & Exception Verifier (C3)\nCondition-Evidence Matrix:\nSATISFIED / VIOLATED / MISSING_INFO / N/A"]
    M4 -->|"Thiếu bằng chứng cho điều kiện quan trọng\n(tối đa 1 vòng)"| M3
    M4 --> G["Consistency Guard + Citation Check"]
    G --> M5["5. Structured Legal Answer Generation (Qwen3-4B)\nKết luận + Mốc hiệu lực + Điều kiện + Ngoại lệ + Căn cứ"]
    M5 --> OUT["Verified Legal Answer"]
```

---

## 3. Đặc tả chi tiết 5 Module

### Module 1: Query Understanding
- **Đầu vào:** Câu hỏi tự nhiên tiếng Việt (có thể kèm vai trò và ngày sự việc từ UI, hoặc trích xuất tự động từ văn bản).
- **Đầu ra (JSON Schema):**
  - `actor_role`: `"employee" | "employer" | "both"`
  - `legal_event`: mã sự kiện pháp lý chuẩn hóa (VD: `employer_unilateral_termination`)
  - `event_date`: ngày ISO `YYYY-MM-DD` (nếu là câu so sánh, trả về danh sách `[date_1, date_2]`; nếu không nêu ngày, dùng `default_reference_date` và đặt `is_date_explicit = false`)
  - `facts`: các sự kiện thực tế trích từ câu hỏi (loại HĐ, thời gian làm việc, lý do chấm dứt, số ngày báo trước, yếu tố bảo vệ đặc biệt).

### Module 2: Legal Condition & Exception Extraction (Đóng góp C1)
- Kết hợp thông tin từ Module 1 và các nút `Condition` / `Exception` gắn với `legal_event` trên Neo4j.
- Sinh ra:
  1. Danh sách điều kiện bắt buộc cần xác minh: $C = \{c_1, c_2, \dots, c_m\}$.
  2. Danh sách ngoại lệ tiềm năng cần rà soát: $E = \{e_1, e_2, \dots, e_n\}$.
  3. Tập truy vấn con (sub-queries) tương ứng từng mục để đảm bảo không điều kiện/ngoại lệ nào bị chìm khi truy xuất đơn lẻ.

### Module 3: Hybrid Temporal Graph Retrieval (Đóng góp C2)
- Với mỗi truy vấn và mốc thời gian $t$:
  - **Temporal Filter:** Chỉ giữ các đơn vị điều luật thỏa mãn:
    $$\text{effective\_from} \le t \quad \land \quad (\text{effective\_to} = \text{NULL} \lor t \le \text{effective\_to})$$
  - **Hybrid Search:** Truy xuất song song Qdrant (Dense `BGE-M3`) và BM25 (Sparse tách từ `Underthesea`), hợp nhất bằng Reciprocal Rank Fusion (RRF), sau đó tái xếp hạng bằng `BGE-Reranker-v2-m3`.
  - **Temporal Graph Expansion:** Từ các nút điều khoản top-k trên Neo4j, duyệt tối đa 2 bước (hops) qua các cạnh `GUIDES`, `REFERENCES`, `EXCEPTION_OF`, `AMENDS` có hiệu lực tại mốc $t$.

### Module 4: Condition & Exception Verification (Đóng góp C3)
- Xây dựng **Condition-Evidence Matrix** cho từng phần tử trong $C \cup E$:
  - Trạng thái: `SATISFIED` | `VIOLATED` | `MISSING_INFO` | `NOT_APPLICABLE`.
  - Bằng chứng: `evidence_ids` bắt buộc thuộc tập đã truy xuất ở Module 3.
  - Giải thích ngắn gọn dựa trên đối chiếu `facts` và nguyên văn điều khoản.
- **Corrective Retrieval Loop:** Nếu điều kiện/ngoại lệ trọng yếu có `evidence_ids = []`, sinh truy vấn bổ sung tập trung vào điều kiện đó (giới hạn tối đa 1 vòng để kiểm soát độ trễ).
- **Consistency Guard (Luật nhất quán xác định):**
  - Nếu có ít nhất 1 ngoại lệ cấm (VD: Điều 37 BLLĐ) ở trạng thái `VIOLATED` $\implies$ gắn cờ kết luận bắt buộc: `ILLEGAL` (trái pháp luật).
  - Nếu không có vi phạm chắc chắn nhưng còn điều kiện cốt lõi ở trạng thái `MISSING_INFO` $\implies$ gắn cờ kết luận: `CONDITIONAL_OR_NEED_MORE_INFO` (không phán quyết tuyệt đối).

### Module 5: Structured Verified Answer Generation
- Dùng `Qwen3-4B` tổng hợp câu trả lời tiếng Việt dễ hiểu từ **Condition-Evidence Matrix** + **Consistency Guard flag** + trích đoạn nguyên văn điều luật.
- Hậu kiểm trích dẫn (Citation Post-check): kiểm tra mọi điều khoản được nêu trong câu trả lời đều tồn tại trong tập bằng chứng đã truy xuất và đúng hiệu lực tại mốc $t$.

---

## 4. Kiểm chứng 4 Đóng góp Dự kiến (Cập nhật cuối Phase 1)

| Mã | Đóng góp dự kiến | Trọng tâm | Trạng thái kiểm chứng qua Literature Review |
|---|---|---|---|
| **C1** | Cơ chế phân rã tình huống pháp luật lao động thành điều kiện bắt buộc & ngoại lệ (Graph-guided) | **Chính** | *Chờ xác nhận cuối Phase 1* |
| **C2** | Cơ chế truy xuất lai kết hợp bộ lọc hiệu lực theo thời gian & đồ thị quan hệ văn bản VN | Hỗ trợ cốt lõi | *Chờ xác nhận cuối Phase 1* |
| **C3** | Cơ chế kiểm chứng Condition–Evidence Matrix, Corrective Loop & Consistency Guard | **Chính** | *Chờ xác nhận cuối Phase 1* |
| **C4** | Bộ benchmark Chấm dứt HĐLĐ Việt Nam (2026) có chú thích điều kiện, ngoại lệ và mốc thời gian | Dữ liệu & Đánh giá | *Chờ xác nhận cuối Phase 1* |
