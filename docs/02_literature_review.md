# 02. Tổng quan Nghiên cứu (Literature Review)

> **Trạng thái:** Hoàn chỉnh (Gate 1 — dựa trên **37 bài báo khoa học** đã xác minh qua ACL Anthology, arXiv API và DOI).  
> **Bảng theo dõi chi tiết:** [`docs/literature/papers_tracker.csv`](./literature/papers_tracker.csv)  
> **Thư viện BibTeX:** [`docs/literature/references.bib`](./literature/references.bib)

---

## 1. Bốn công trình "Mỏ neo" năm 2026 (Anchor Papers)

### 1.1. [P01] Nguyen Minh Chi et al. (NLLP 2026 @ EMNLP 2026)
- **Tiêu đề:** *Cross-Lingual Legal QA for Vietnamese Labour Law: Retrieval, Translation, and Verifier-Guided Correction* (`2026.nllp-1.21` / `arXiv:2609.27376`)
- **Đóng góp & Kết quả:** Xây dựng bộ đánh giá song ngữ Anh–Việt gồm **231 cặp QA** Luật Lao động VN (trong đó **75 câu** chú thích **5 hiện tượng suy luận pháp lý khó**); so sánh truy xuất xuyên ngôn ngữ (Dense $R@5 = 0.358$ vượt xa learned-sparse $0.032$); đề xuất **Verifier-Guided Correction** (tách mệnh đề, kiểm tra khả năng truy tới trích dẫn và suy luận tương thích) cùng **6 chẩn đoán faithfulness tự động** (*citations, modality, exceptions, procedures, conclusions, evidential support*).
- **Hạn chế cốt lõi:** Verifier chỉ cải thiện bảo toàn trích dẫn (`+0.022` đến `+0.034`), **không mang lại cải thiện đáng tin cậy ở các chiều còn lại**. Đánh giá con người chỉ rõ pipeline vẫn yếu ở **tính đầy đủ quy trình (*procedural completeness*) và bỏ sót điều kiện pháp lý bắt buộc**. Không có đồ thị tri thức theo thời gian hay xử lý câu hỏi thiếu dữ kiện.

### 1.2. [P02] Zerui Chen et al. (ACL 2026 Main — Long Papers)
- **Tiêu đề:** *LegalGraphRAG: Multi-Agent Graph Retrieval-Augmented Generation for Reliable Legal Reasoning* (`2026.acl-long.1738`, tr. 37455–37484)
- **Đóng góp & Kết quả:** Xây dựng **Hierarchical Legal Graph (HLG)** tách biệt tình tiết vụ án, điều luật và nguyên tắc pháp lý + kiến trúc **3 tác tử (*Researcher, Auditor, Adjudicator*)** dùng backbone mặc định **`Qwen3-8B`**, embedding **`BGE-M3`**, xây đồ thị bằng `GPT-4o-mini`; đánh giá trên luật hình sự Trung Quốc (**CAIL2018**, **CMDL**). Ablation cho thấy bỏ cấu trúc phân cấp làm giảm ~7.2%, bỏ *Auditor* làm giảm mạnh độ chính xác & khả năng truy vết.
- **Hạn chế cốt lõi:** Đồ thị **tĩnh** (không có `[effective_from, effective_to]`), đánh giá trên dự đoán tội danh/mức án Trung Quốc thay vì tuân thủ đa điều kiện Luật Lao động VN, chi phí multi-agent cao và chưa thiết kế kiểm chứng điều kiện/ngoại lệ hoặc báo thiếu dữ kiện (`MISSING_INFO`) cho mô hình nhỏ `Qwen3-4B`.

### 1.3. [P03] Vuong T. Pham & Minh Phan (DS Journal, Jan 2026)
- **Tiêu đề:** *Integrating Knowledge Graph with Retrieval-Augmented Generation for Vietnamese Legal Question Answering* (DOI: `10.59232/DST-V5I1P101`)
- **Đóng góp & Kết quả:** Xây dựng Document-Aware KG phân cấp văn bản luật Việt Nam (`Document → Chapter → Section → Article → Clause → Point` + cross-references) + hybrid ranking + constrained citation prompting; đạt **85,7% Answer Accuracy** trên 3 lĩnh vực (Giao dịch điện tử, Đất đai, Lao động), vượt BM25 (62,3%) và pure LLM (71,5%).
- **Hạn chế cốt lõi:** Khẳng định **GraphRAG tĩnh cho luật VN không còn đủ mới**; thiếu lọc hiệu lực theo thời gian, thiếu vòng kiểm chứng điều kiện/ngoại lệ và xử lý câu thiếu dữ kiện.

### 1.4. [P04] Thi Vuong Pham et al. (SJCS, Mar 2026)
- **Tiêu đề:** *A Self-Reflection Mechanism for Reducing Hallucination in Vietnamese Legal Question Answering Systems* (DOI: `10.64539/sjcs.v2i1.2026.380`)
- **Đóng góp & Kết quả:** Công trình nối tiếp trực tiếp từ `P03`, chuyên sâu vào **Luật Lao động VN** (18 văn bản, 489 khái niệm, 1.876 quan hệ, 3.245 bộ ba, **200 câu kiểm thử**). Tích hợp vòng lặp **Self-Reflection** (*generate–evaluate–refine*, trung bình 1,8 vòng/câu) với điểm lai ($\alpha = 0.4$ khớp ngữ cảnh + $\beta = 0.6$ độ tự tin sigmoid), nâng accuracy **81,5% → 86,7%** và giảm hallucination **18,7% → 9,3%**.
- **Hạn chế được chính tác giả ghi nhận:** Điểm tự tin nội tại + khớp ngữ nghĩa vẫn **bỏ sót các mâu thuẫn logic tinh vi** (cần entailment/condition verifier chặt hơn); hành vi trước **câu hỏi mơ hồ/đa mục đích** chưa được kiểm thử sâu; không có bộ lọc hiệu lực thời gian 2025–2026 hay phân rã điều kiện/ngoại lệ bắt buộc.

---

## 2. Tổng hợp Theo 4 Trụ cột Nghiên cứu (37 bài báo)

### 2.1. Trụ cột A: Legal RAG, Truy xuất Pháp lý & Benchmark Luật Việt Nam (`P05`–`P14`, `P20`)
- **Xu hướng nghiên cứu:**
  - *Bằng chứng thực nghiệm về giới hạn của RAG pháp lý thuần túy:* Magesh et al. (`P10`, JELS 2025) kiểm toán các công cụ RAG thương mại hàng đầu (Lexis+ AI, Westlaw AI) và phát hiện tỷ lệ ảo giác vẫn ở mức **17%–33%**, chứng minh chỉ dùng RAG cơ bản không đủ an toàn cho lĩnh vực pháp luật. Pipitone & Alami (`P09`, LegalBench-RAG 2024) chỉ ra nút thắt lớn nằm ở độ chính xác truy xuất cấp đoạn trích (snippet-level retrieval).
  - *Hệ sinh thái truy xuất & QA pháp luật Việt Nam (2023–2026):* Chuỗi cuộc thi **ALQAC 2023–2025** (`P12`–`P14`) thúc đẩy bài toán truy xuất điều luật và hỏi đáp (mở rộng sang câu hỏi tình huống từ ALQAC 2024). Các kỹ thuật kết hợp hybrid retrieval + Reciprocal Rank Fusion (RRF) + cross-encoder reranking (`P08`) và embedding đa ngôn ngữ độ dài 8.192 token như **BGE-M3** (`P11`) cùng mô hình nhỏ đa ngôn ngữ có hybrid thinking như **Qwen3** (`P20`) trở thành chuẩn nền tảng. Gần đây, các bộ benchmark quy mô lớn cho luật Việt Nam xuất hiện dồn dập: **VLegal-Bench** (`P06`, 10.450 mẫu theo thang Bloom), **ViLegalNLI** (`P07`, 42.012 cặp suy luận điều kiện/phủ định), và **ViLegalExpert** (`P05`, >172.000 câu hỏi tư vấn thực tế ở 34 lĩnh vực).
- **Khoảng trống chung của Trụ cột A:** Hầu hết benchmark và hệ RAG luật VN vận hành trên **snapshot luật tĩnh**, đánh giá độ chính xác tổng quát hoặc truy xuất văn bản đơn lẻ, **chưa có bộ đánh giá chuyên sâu cho Chấm dứt HĐLĐ kèm checklist điều kiện bắt buộc, ngoại lệ cấm và mốc hiệu lực chuyển giao 2025–2026**.

### 2.2. Trụ cột B: Legal Knowledge Graph & GraphRAG (`P02`, `P03`, `P15`–`P19`)
- **Xu hướng nghiên cứu:**
  - *GraphRAG tổng quát:* Microsoft GraphRAG (`P16`) dùng phân cụm cộng đồng Leiden và tóm tắt phân cấp cho câu hỏi tổng quan; LightRAG (`P17`) tối ưu chi phí truy xuất hai tầng (entity + theme); HippoRAG 2 (`P18`) kết hợp dense retrieval với Personalized PageRank trên đồ thị hai loại nút để không bị tụt điểm trên câu hỏi sự kiện đơn giản; G-Retriever (`P19`) giải bài toán tối ưu cây Steiner (PCST) chọn tiểu đồ thị.
  - *Chuyên biệt hóa cho đồ thị pháp luật:* Trong miền luật, trích xuất thực thể mở (open-IE) của GraphRAG tổng quát làm mất cấu trúc phân cấp bắt buộc của văn bản quy phạm pháp luật. Do đó, các công trình mới chuyển sang **Ontology-driven & Hierarchical Legal KG**: Pham et al. (`P03`, DS Journal 2026 & `P15`, Informatica 2026) mô hình hóa trực tiếp cây `Document → Chapter → Section → Article → Clause → Point` cùng tham chiếu chéo cho luật VN; Chen et al. (`P02`, ACL 2026) chứng minh bỏ cấu trúc phân cấp làm giảm ~7,2% hiệu năng suy luận.
- **Khoảng trống chung của Trụ cột B:** Các đồ thị luật VN hiện có (`P03`, `P15`) và đa tác tử (`P02`) đều là **đồ thị tĩnh** (chưa lưu song song các phiên bản sửa đổi kèm `[effective_from, effective_to]` trên nút/cạnh) và chủ yếu mô hình hóa quan hệ dẫn chiếu (`REFERENCES`), **chưa tích hợp tường minh tầng sự kiện – điều kiện bắt buộc (`REQUIRES_CONDITION`) và ngoại lệ cấm (`EXCEPTION_OF`)** phục vụ kiểm chứng câu trả lời.

### 2.3. Trụ cột C: Temporal IR, Temporal GraphRAG & Hiệu lực Pháp luật theo Thời gian (`P21`–`P29`)
- **Xu hướng nghiên cứu:**
  - *Temporal RAG & Temporal GraphRAG tổng quát (2024–2026):* MRAG (`P28`, 2024) phân rã câu hỏi nhạy cảm thời gian kết hợp xếp hạng lai ngữ nghĩa–thời gian; ChronoRAG (`P27`, 2025) sắp xếp lại đoạn văn theo trật tự thời gian; Zep (`P23`, 2025) dùng đồ thị lưỡng thời gian (bi-temporal KG) giữ lại lịch sử cạnh cũ thay vì ghi đè; TG-RAG (`P24`), T-GRAG (`P25`), STAR-RAG (`P26`) và IA-RAG (`P29`, 2026 — dùng đại số khoảng Allen) giải quyết xung đột tri thức biến đổi theo thời gian trên đồ thị.
  - *Bước tiến mới nhất trong Temporal Legal Graph RAG:* Hai công trình liên tiếp của Hudson de Martim — **SAT-Graph RAG** (`P21`, 04/2025) và **Deterministic Legal Agents** (`P22`, 10/2025) — chỉ ra RAG phẳng "mù về thời gian và cấu trúc bộ phận" (*diachronically and mereologically blind*), nên đề xuất ontology lấy cảm hứng từ LRMoo/FRBRoo tách biệt *Legal Work*, *Component Temporal Version (CTV)* và *Legislative Action* để tái dựng chính xác điều luật tại một ngày $t$ trên luật liên bang Brazil.
- **Khoảng trống chung của Trụ cột C:** Các phương pháp Temporal GraphRAG tổng quát (`P23`–`P29`) không có ngữ nghĩa văn bản luật (sửa đổi/thay thế/hướng dẫn thi hành). Ngược lại, **SAT-Graph RAG (`P21`) & Deterministic Legal Agents (`P22`)** giải quyết xuất sắc việc *tái dựng đúng nguyên văn luật tại ngày $t$* trên luật Brazil, nhưng **chưa giải quyết bài toán phân tích tình huống thực tế của người lao động/doanh nghiệp** (phân rã điều kiện bắt buộc, phát hiện ngoại lệ cấm như Điều 37, hay xử lý thông tin người dùng cung cấp còn thiếu).

### 2.4. Trụ cột D: Suy luận Điều kiện – Ngoại lệ, Kiểm chứng & Từ chối Phán bừa (`P01`, `P04`, `P30`–`P37`)
- **Xu hướng nghiên cứu:**
  - *Suy luận luật thành văn có điều kiện & ngoại lệ:* SARA (`P30`, 2020) và LegalBench (`P32`, 2023) cho thấy LLM yếu nhất ở bước áp dụng quy phạm (rule application) khi có nhiều điều kiện số học và ngoại lệ. **ConditionalQA** (`P31`, TACL 2022) đặt nền móng cho bài toán câu trả lời có điều kiện (liệt kê các điều kiện chưa được thỏa mãn trong kịch bản người dùng) và chỉ ra F1 có điều kiện tụt rất xa so với QA thông thường.
  - *Cơ chế kiểm chứng & truy xuất sửa lỗi:* Self-RAG (`P33`, ICLR 2024) và CRAG (`P34`, 2024) mở ra xu hướng tự đánh giá độ phù hợp bằng chứng và kích hoạt truy xuất bổ sung (*corrective retrieval*) trước khi sinh. Tuy nhiên, trong miền Luật Lao động VN, cả claim-verifier của `P01` (NLLP 2026) lẫn self-reflection của `P04` (SJCS 2026) đều chỉ kiểm tra bám sát trích dẫn/ngữ cảnh chung, vẫn bỏ sót điều kiện bắt buộc và mâu thuẫn logic tinh vi.
  - *Hạn chế của thước đo RAG chuẩn & vấn đề thiếu dữ kiện:* RAGAS (`P35`, EACL 2024) đánh giá Faithfulness/Relevance chung nhưng không phát hiện được thiếu điều kiện pháp lý bắt buộc hay sai mốc hiệu lực. Đặc biệt, khảo sát của Wen et al. (`P36`, TACL 2025) và thực nghiệm quy mô lớn **AbstentionBench** (`P37`, 06/2025) chứng minh **ngay cả các mô hình reasoning hiện đại vẫn thường xuyên thất bại trong việc từ chối phán quyết khi gặp câu hỏi thiếu dữ kiện hoặc lỗi thời**.
- **Khoảng trống chung của Trụ cột D:** Thiếu một cơ chế kết hợp **phân rã điều kiện–ngoại lệ có hướng dẫn từ đồ thị (C1)**, **truy xuất sửa lỗi theo từng điều kiện thiếu bằng chứng (lấy cảm hứng từ CRAG)**, và **Consistency Guard xác định** trên ma trận `SATISFIED / VIOLATED / MISSING_INFO` để khắc phục điểm yếu abstention của LLM nhỏ (`Qwen3-4B`).

---

## 3. Kết luận Tổng quan: Điểm Giao Nghiên cứu (Research Sweet Spot)

Tổng hợp 37 bài báo cho thấy các công trình trước mới giải quyết rời rạc từng mảnh ghép:
- **Trụ cột A & B (`P03`, `P05`, `P15`)**: Cấu trúc văn bản luật Việt Nam + KG tĩnh.
- **Trụ cột C (`P21`, `P22`, `P24`, `P25`)**: Đồ thị có hiệu lực thời gian nhưng chưa làm phân rã điều kiện/ngoại lệ tình huống Luật Lao động VN.
- **Trụ cột D (`P01`, `P04`, `P31`, `P34`, `P37`)**: Kiểm chứng trích dẫn/ảo giác chung hoặc chỉ ra lỗ hổng điều kiện & abstention nhưng chưa tích hợp vào Temporal Legal GraphRAG.

**CT-LegalRAG** được thiết kế đúng tại giao điểm của cả 4 trụ cột này — vừa kế thừa cấu trúc văn bản luật VN (`P03`, `P15`), mô hình hóa phiên bản thời gian (`P21`), vòng truy xuất sửa lỗi (`P34`), vừa tạo ra đóng góp trọng tâm mới ở **phân rã điều kiện–ngoại lệ có hướng dẫn đồ thị (`C1`)** và **kiểm chứng ma trận Điều kiện–Bằng chứng kèm Consistency Guard (`C3`)** cùng bộ benchmark Chấm dứt HĐLĐ mốc 2026 (`C4`).
