# 02. Tổng quan Nghiên cứu (Literature Review)

> **Mục tiêu Phase 1:** Khảo sát **30–50 bài báo** trong 4 trụ cột liên quan, đặc biệt mổ xẻ 3 công trình "mỏ neo" năm 2026 để xác định bằng chứng thuyết phục cho Research Gap.  
> **Bảng quản lý danh sách bài báo:** [`docs/literature/papers_tracker.csv`](./literature/papers_tracker.csv)

---

## 1. Ba công trình "Mỏ neo" năm 2026 (Bắt buộc đọc toàn văn trước tiên)

### 1.1. Nguyen Minh Chi et al. (NLLP 2026 @ EMNLP 2026)
- **Tiêu đề:** *Cross-Lingual Legal QA for Vietnamese Labour Law: Retrieval, Translation, and Verifier-Guided Correction*
- **Tác giả:** Nguyen Minh Chi, Mo El-Haj, Nguyen Ha Thanh, Dawn Knight, Paul Rayson
- **Đóng góp chính:**
  - Xây dựng bộ đánh giá song ngữ Anh–Việt gồm **231 cặp QA** về pháp luật lao động Việt Nam, trong đó **75 câu** được chú thích các hiện tượng suy luận pháp lý khó.
  - Đánh giá khoảng cách truy xuất xuyên ngôn ngữ (dense vs sparse/hybrid) và đề xuất cơ chế kiểm chứng (verifier-guided correction) để sửa lỗi trích dẫn và mâu thuẫn logic.
- **Hạn chế / Điểm mở cho nghiên cứu của ta *(cần xác minh lại nguyên văn khi đọc full paper)*:**
  - Cơ chế kiểm chứng cải thiện bảo toàn trích dẫn nhưng chưa cải thiện đáng tin cậy trên tất cả khía cạnh còn lại.
  - Đánh giá con người chỉ ra hệ thống vẫn thiếu sót về **tính đầy đủ của quy trình pháp lý và các điều kiện bắt buộc**.
  - *(TODO sau khi đọc full paper: ghi chú rõ xem họ có xét hiệu lực văn bản theo thời gian và ngoại lệ có cấu trúc không, bộ dữ liệu 231 câu có tải được không.)*

### 1.2. Zerui Chen et al. (ACL 2026)
- **Tiêu đề:** *LegalGraphRAG: Multi-Agent Graph Retrieval-Augmented Generation for Reliable Legal Reasoning*
- **Tác giả:** Zerui Chen, Qinggang Zhang, Zhishang Xiang, Zhimin Wei, Linfeng Gao, Xiao Huang, Zhihong Zhang, Jinsong Su
- **Đóng góp chính:**
  - Đề xuất đồ thị pháp lý phân cấp (hierarchical legal graph) kết hợp hệ thống đa tác tử (Researcher, Auditor, Adjudicator) để truy xuất, kiểm toán và tổng hợp suy luận pháp lý đa tầng.
- **Hạn chế / Điểm mở cho nghiên cứu của ta *(cần xác minh khi đọc full paper)*:**
  - Tập trung vào kiến trúc multi-agent trên đồ thị tĩnh; cần kiểm tra xem họ có xử lý **hiệu lực theo thời gian (`event_date`)**, **phân rã điều kiện/ngoại lệ bắt buộc cho bài toán thiếu dữ kiện**, và **chi phí/độ trễ trên LLM nhỏ (4B)** hay không.

### 1.3. Vuong T. Pham & Minh Phan (DS Journal of Digital Science and Technology, Vol. 5, Issue 1, Jan 2026)
- **Tiêu đề:** *Integrating Knowledge Graph with Retrieval-Augmented Generation for Vietnamese Legal Question Answering*
- **Đóng góp chính:**
  - Xây dựng Document-Aware Knowledge Graph theo cấu trúc văn bản luật Việt Nam (`Document → Chapter → Section → Article → Clause → Point`) kèm quan hệ tham chiếu chéo, kết hợp xếp hạng lai và sinh câu trả lời có trích dẫn.
  - Đạt **85,7% Answer Accuracy** trên bộ thử nghiệm 3 lĩnh vực (Luật Giao dịch điện tử, Luật Đất đai, Luật Lao động), vượt BM25 (62,3%) và pure LLM (71,5%).
- **Hạn chế / Điểm mở cho nghiên cứu của ta *(cần xác minh khi đọc full paper)*:**
  - Chứng minh rằng chỉ dựng GraphRAG tĩnh cho pháp luật Việt Nam đã không còn đủ mới.
  - Cần kiểm tra kỹ: bộ test của họ có bài toán **thay đổi hiệu lực theo thời gian**, **kiểm chứng độ bao phủ điều kiện & ngoại lệ**, hay **câu hỏi tình huống thiếu dữ kiện** không?

---

## 2. Khảo sát theo 4 Trụ cột Nghiên cứu (Mục tiêu: 30–50 bài)

### Trụ cột A: Legal RAG & Vietnamese Legal QA (Mục tiêu: 10–12 bài)
*(Gợi ý từ khóa tìm kiếm: `Vietnamese Legal QA`, `ALQAC`, `LegalBench-RAG`, `Vietnamese statutory retrieval`, `BGE-M3 legal Vietnamese`)*
- [ ] Tổng hợp chuỗi cuộc thi & bài báo ALQAC (2021–2025/2026) về truy xuất và hỏi đáp pháp luật Việt Nam.
- [ ] Tổng hợp các công trình Legal RAG mới (2024–2026) đánh giá hallucination và citation grounding.
- *Tóm tắt xu hướng & hạn chế chung:* `TODO`

### Trụ cột B: Legal Knowledge Graph & GraphRAG (Mục tiêu: 8–12 bài)
*(Gợi ý từ khóa: `LegalGraphRAG`, `Ontology-based legal knowledge graph`, `statutory knowledge graph`, `GraphRAG legal reasoning`)*
- [ ] So sánh thiết kế Ontology pháp luật (ELI, Akoma Ntoso, cấu trúc Điều–Khoản–Điểm VN).
- [ ] So sánh cách mở rộng ngữ cảnh đồ thị (1-hop/2-hop, community summary vs structured subgraph traversal).
- *Tóm tắt xu hướng & hạn chế chung:* `TODO`

### Trụ cột C: Temporal Information Retrieval & Temporal Legal Reasoning (Mục tiêu: 8–12 bài)
*(Gợi ý từ khóa: `Temporal RAG`, `Temporal Knowledge Graph QA`, `point-in-time legal retrieval`, `statutory amendment tracking`, `time-aware RAG`)*
- [ ] Phân biệt các dạng bài toán thời gian: *Point-in-time validity* (tại ngày $t$), *Temporal comparison* (trước vs sau sửa đổi), *Implicit temporal reasoning*.
- [ ] Phân tích cách biểu diễn thời gian trên đồ thị (bitemporal / valid-time interval `[effective_from, effective_to]` trên cả Node và Edge).
- *Tóm tắt xu hướng & hạn chế chung:* `TODO`

### Trụ cột D: Condition-aware Statutory Reasoning & Evidence Verification (Mục tiêu: 8–12 bài)
*(Gợi ý từ khóa: `Statutory reasoning`, `Legal condition extraction`, `Legal exception handling`, `Verifier-guided RAG`, `Self-RAG`, `Corrective RAG`, `CRAG`, `ConditionalQA`)*
- [ ] Phân tích các bài toán có điều kiện & ngoại lệ (VD: ConditionalQA, SARA, LegalBench statutory rule application).
- [ ] Phân tích cơ chế kiểm chứng (Self-RAG, CRAG, NLLP 2026 Verifier) — sự khác biệt giữa **Citation Verification** (đã có nhiều) và **Condition & Exception Coverage Verification** (còn nhiều khoảng trống).
- *Tóm tắt xu hướng & hạn chế chung:* `TODO`

---

## 3. Tổng kết khoảng trống rút ra từ Literature Review
*(Điền sau khi hoàn thành tối thiểu 30 bài trong `papers_tracker.csv` và lập xong `03_research_gap_matrix.md`.)*
- Khoảng trống 1: `TODO`
- Khoảng trống 2: `TODO`
- Khoảng trống 3: `TODO`
