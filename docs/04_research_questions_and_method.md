# 04. Câu hỏi Nghiên cứu & Phương pháp Đề xuất (CT-LegalRAG)

> **Trạng thái:** Đã chốt tại Gate 1 (sau khi kiểm chứng qua 37 bài báo trong `02_literature_review.md` và `03_research_gap_matrix.md`).

---

## 1. Câu hỏi Nghiên cứu (Research Questions) & Giả thuyết (Hypotheses)

| Mã | Câu hỏi Nghiên cứu (RQ) | Giả thuyết (H) | Đóng góp tương ứng |
|---|---|---|---|
| **RQ1** | Việc phân rã câu hỏi tình huống thành tập **điều kiện pháp lý bắt buộc và ngoại lệ tiềm năng** có hướng dẫn từ đồ thị trước khi truy xuất có cải thiện khả năng thu hồi đầy đủ căn cứ đa điều khoản và nâng `Condition Coverage` so với truy xuất trực tiếp (M1–M4) hay không? | **H1:** Graph-guided Condition Decomposition tăng đáng kể `Recall@K` đa điều khoản và `Condition Coverage` trên các tình huống phức tạp (`Q2_condition`, `Q4_multihop`), khắc phục điểm yếu *procedural completeness* đã ghi nhận ở `P01` (NLLP 2026). | **C1** |
| **RQ2** | Việc tích hợp **bộ lọc hiệu lực theo thời gian (`event_date`)** đồng thời trên chỉ mục lai (Qdrant + BM25) và các cạnh quan hệ của Temporal Legal Knowledge Graph có giải quyết được lỗi áp nhầm phiên bản luật ở các mốc chuyển giao 2021–2026 hay không? | **H2:** Hybrid Temporal Graph Retrieval nâng `Temporal Accuracy` vượt trội so với Hybrid RAG (M2) và Static GraphRAG (M3) trên nhóm `Q5_temporal` và `Q6_compare`. | **C2** |
| **RQ3** | Cơ chế kiểm chứng **Condition–Evidence Matrix** kết hợp vòng truy xuất sửa lỗi (*Corrective Loop*) và **Consistency Guard xác định** có giúp tăng `Exception Coverage`, giảm ảo giác trích dẫn và ngăn phán bừa trên câu hỏi thiếu dữ kiện ngay cả với mô hình nhỏ (`Qwen3-4B`) hay không? | **H3:** Bước kiểm chứng cấu trúc + Consistency Guard cải thiện có ý nghĩa thống kê ($p < 0.05$) trên `Exception Coverage`, `Citation F1`, `Answer Accuracy` và xử lý đúng cờ `MISSING_INFO` — khắc phục điểm yếu abstention của reasoning LLM đã chứng minh ở `P37` (AbstentionBench 2025). | **C3** |
| **RQ4** | Mức đánh đổi (trade-off) giữa **độ chính xác pháp lý** và **độ trễ / số token tiêu thụ** của CT-LegalRAG trên `Qwen3-4B` so với các baseline M1–M4 là như thế nào? | **H4:** Dù độ trễ tăng có kiểm soát do thêm bước phân rã và kiểm chứng (tương tự đánh đổi ở `P04`, `P02`), mức cải thiện ở `Condition Coverage`, `Exception Coverage` và `Temporal Accuracy` vượt trội rõ rệt và khả thi cho ứng dụng tư vấn tuân thủ thực tế. | Tổng thể + **C4** |

---

## 2. Kiến trúc Tổng thể CT-LegalRAG

```mermaid
flowchart TD
    Q["User Query + Optional Role & Event Date"] --> M1["1. Query Understanding\n(Actor, Legal Event, Event Date t, Facts)"]
    M1 --> M2["2. Legal Condition & Exception Extraction (C1)\nGraph-guided Decomposition:\nRequired Conditions C + Potential Exceptions E + Sub-queries"]
    M2 --> M3["3. Hybrid Temporal Graph Retrieval (C2)\nQdrant (BGE-M3) + BM25 (Underthesea)\n+ Temporal Filter(t) + Neo4j Graph Traversal(t)\n+ BGE-Reranker-v2-m3"]
    M3 --> M4["4. Condition & Exception Verifier (C3)\nCondition-Evidence Matrix:\nSATISFIED / VIOLATED / MISSING_INFO / N/A"]
    M4 -->|"Điều kiện trọng yếu thiếu bằng chứng\n(Corrective Loop: tối đa 1 vòng)"| M3
    M4 --> G["Deterministic Consistency Guard\n+ Citation Grounding Check"]
    G --> M5["5. Structured Legal Answer Generation (Qwen3-4B)\nKết luận + Mốc hiệu lực + Điều kiện + Ngoại lệ + Dữ kiện thiếu + Căn cứ"]
    M5 --> OUT["Verified Legal Answer"]
```

---

## 3. Đặc tả Hình thức & Thiết kế 5 Module

### Module 1: Query Understanding
- **Đầu vào:** Câu hỏi tự nhiên tiếng Việt $q$ (có thể kèm vai trò và ngày tham chiếu từ UI).
- **Kỹ thuật:** Gọi `Qwen3-4B` chế độ `/no_think` + JSON Schema (Pydantic validation) để trích xuất nhanh, sạch:
  - `actor_role` $\in \{\text{employee}, \text{employer}, \text{both}\}$
  - `legal_event`: mã sự kiện chuẩn hóa khớp nút `:LegalEvent` trên Neo4j
  - `event_dates`: danh sách mốc ngày $[t]$ (hoặc $[t_1, t_2]$ cho câu so sánh `Q6_compare`; nếu câu không nêu ngày, dùng `default_reference_date` và đặt `is_date_explicit = false`)
  - `extracted_facts`: tập sự kiện thực tế người dùng cung cấp (loại HĐ, thời gian làm việc, số ngày báo trước, lý do, dấu hiệu thai sản/nuôi con nhỏ/ốm đau/HĐ điện tử...).

### Module 2: Legal Condition & Exception Extraction (Đóng góp C1)
- **Động lực:** Khắc phục lỗi bỏ sót điều kiện/quy trình của truy xuất phẳng (`P01`, `P31`).
- **Cơ chế Graph-guided Decomposition:**
  1. Từ `legal_event` và mốc ngày $t$, truy vấn Neo4j lấy danh sách khung các nút `:LegalCondition` (`REQUIRES_CONDITION`) và `:LegalException` (`HAS_EXCEPTION`) có điều khoản `:LegalUnit` còn hiệu lực tại $t$.
  2. Dùng `Qwen3-4B` tinh chỉnh danh sách $C = \{c_1, \dots, c_m\}$ và $E = \{e_1, \dots, e_n\}$ theo ngữ cảnh thực tế của câu hỏi $q$ và sinh các truy vấn con $q_{c_k}, q_{e_j}$ nhắm vào từng điều kiện/ngoại lệ.
  - *(So sánh với biến thể `prompt_only` trên tập Dev ở Phase 4 để chứng minh ưu thế ổn định trên LLM 4B).*

### Module 3: Hybrid Temporal Graph Retrieval (Đóng góp C2)
- **Ràng buộc hiệu lực thời gian** (kế thừa triết lý phiên bản điều khoản của `P21` SAT-Graph RAG nhưng tinh gọn cho luật VN): Một đơn vị điều khoản $u$ (hoặc cạnh $r$) chỉ hợp lệ tại mốc ngày $t$ khi và chỉ khi:
  $$\text{Valid}(u, t) \iff u.\text{effective\_from} \le t \;\land\; \bigl(u.\text{effective\_to} = \text{NULL} \;\lor\; t \le u.\text{effective\_to}\bigr)$$
- **Quy trình truy xuất cho mỗi mốc ngày $t$:**
  1. **Hybrid Retrieval có lọc thời gian:** Chạy song song Qdrant Dense (`BGE-M3` có payload filter $\text{Valid}(u, t)$) và BM25 (`Underthesea` + custom tokenizer giữ nguyên số hiệu `Điều 36`, `74/2025/QH15`, lọc $\text{Valid}(u, t)$).
  2. **Fusion & Rerank:** Hợp nhất danh sách bằng Reciprocal Rank Fusion (RRF, $k=60$) rồi tái xếp hạng bằng `BGE-Reranker-v2-m3`.
  3. **Temporal Graph Expansion (Neo4j):** Từ top-$k$ điều khoản, duyệt tối đa 2 bước theo các cạnh `GUIDES`, `REFERENCES`, `EXCEPTION_OF`, `AMENDS`, `REPLACES` thỏa mãn $\text{Valid}(r, t)$ và $\text{Valid}(u', t)$.
  4. Ánh xạ bằng chứng vào từng điều kiện/ngoại lệ tương ứng: $\text{Evidence}(x) \subseteq \mathcal{U}_t$.

### Module 4: Condition & Exception Verification (Đóng góp C3)
- **Động lực:** Giải quyết giới hạn của claim-verifier (`P01`), self-reflection tổng thể (`P04`), và lỗi abstention của reasoning LLM (`P37`).
- **Condition–Evidence Matrix:** Với mỗi mục $x \in C \cup E$, `Qwen3-4B` đối chiếu `extracted_facts` với $\text{Evidence}(x)$ để gán:
  - Trạng thái điều kiện $s(c) \in \{\text{SATISFIED}, \text{VIOLATED}, \text{MISSING\_INFO}, \text{NOT\_APPLICABLE}\}$
  - Trạng thái ngoại lệ $s(e) \in \{\text{TRIGGERED\_VIOLATED}, \text{TRIGGERED\_WAIVED}, \text{MISSING\_INFO}, \text{NOT\_APPLICABLE}\}$
  - `supporting_unit_ids` bắt buộc là tập con của $\mathcal{U}_t$ (chặn bịa điều luật từ đầu).
- **Corrective Retrieval Loop (lấy cảm hứng từ `P34` CRAG):** Nếu tồn tại mục bắt buộc $x \in C \cup E$ có $\text{Evidence}(x) = \emptyset$, sinh truy vấn bổ sung cho riêng $x$ và gọi lại Module 3 (giới hạn tối đa **1 vòng** để khống chế độ trễ).
- **Deterministic Consistency Guard (Luật nhất quán xác định):**
  $$\text{Verdict} = \begin{cases} \text{ILLEGAL} & \text{nếu } \exists\, e \in E: s(e) = \text{TRIGGERED\_VIOLATED} \;\lor\; \exists\, c \in C: s(c) = \text{VIOLATED} \\ \text{CONDITIONAL\_NEED\_INFO} & \text{nếu không có vi phạm và } \exists\, x \in C \cup E: s(x) = \text{MISSING\_INFO} \\ \text{LEGAL} & \text{nếu mọi } c \in C \text{ là SATISFIED/N/A và không có ngoại lệ cấm bị vi phạm} \end{cases}$$

### Module 5: Structured Verified Answer Generation
- Nhận đầu vào là **Condition–Evidence Matrix**, **Verdict đã khóa từ Consistency Guard**, mốc ngày $t$ và trích đoạn nguyên văn điều luật trong $\mathcal{U}_t$.
- `Qwen3-4B` tổng hợp câu trả lời tiếng Việt có cấu trúc 5 phần: *(1) Kết luận pháp lý → (2) Mốc thời gian & Văn bản áp dụng → (3) Đối chiếu từng điều kiện bắt buộc → (4) Rà soát ngoại lệ & nhóm bảo vệ đặc biệt → (5) Thông tin còn thiếu (nếu có) & Danh mục căn cứ pháp lý*.
- **Citation Post-check:** Quét regex toàn bộ số hiệu Điều/Khoản/Văn bản trong câu trả lời và xác minh 100% đều nằm trong $\mathcal{U}_t$ (loại bỏ triệt để citation hallucination).

---

## 4. Kiểm chứng 4 Đóng góp Nghiên cứu (Đã xác nhận tại Gate 1)

| Mã | Đóng góp | Trọng tâm | Xác nhận tính mới sau Literature Review (37 bài) |
|---|---|---|---|
| **C1** | **Graph-guided Condition & Exception Decomposition** cho tình huống pháp luật lao động VN | **Chính** | **Đã xác nhận:** Cả 4 bài 2026 (`P01`–`P04`) và hệ luật VN (`P05`, `P15`) đều chưa có bước phân rã điều kiện/ngoại lệ có hướng dẫn từ đồ thị trước khi truy xuất. |
| **C2** | **Hybrid Temporal Graph Retrieval** hỗ trợ hiệu lực văn bản `[from, to]` & chuyển giao 2025–2026 cho Luật Lao động VN | Hỗ trợ cốt lõi | **Đã xác nhận:** Tất cả hệ GraphRAG luật VN (`P03`, `P04`, `P15`) và `P02` (ACL 2026) đều dùng đồ thị tĩnh; `P21`–`P22` (2025) mới dừng ở tái dựng văn bản luật Brazil. |
| **C3** | **Condition–Evidence Matrix Verifier + Corrective Loop + Deterministic Consistency Guard** (tối ưu cho `Qwen3-4B`) | **Chính** | **Đã xác nhận:** Giải quyết trực tiếp điểm yếu *procedural completeness* (`P01`), lỗi logic tinh vi (`P04`) và lỗi abstention trên câu thiếu dữ kiện (`P37`). |
| **C4** | **Bộ Benchmark Chấm dứt HĐLĐ VN (2026)** có chú thích cấu trúc điều kiện, ngoại lệ, mốc thời gian & câu thiếu dữ kiện | Dữ liệu & Đánh giá | **Đã xác nhận:** Khác biệt rõ rệt về cấu trúc chú thích so với `P01` (231 câu EN–VI), `P04` (200 câu tĩnh) và `P05` (ViLegalExpert tổng quát). |
