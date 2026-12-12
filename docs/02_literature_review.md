# 02. Tổng quan Nghiên cứu (Literature Review)

> **Mục tiêu Phase 1:** Khảo sát **30–50 bài báo** trong 4 trụ cột liên quan, bắt đầu từ việc mổ xẻ sâu **4 công trình "mỏ neo" năm 2026** (hoàn thành `P1.1`) để tạo bằng chứng trực diện cho Research Gap.  
> **Bảng quản lý danh sách bài báo:** [`docs/literature/papers_tracker.csv`](./literature/papers_tracker.csv)  
> **Thư viện BibTeX:** [`docs/literature/references.bib`](./literature/references.bib)

---

## 1. Bốn công trình "Mỏ neo" năm 2026 (Đã hoàn tất kiểm chứng ở `P1.1`)

### 1.1. [P01] Nguyen Minh Chi et al. (NLLP 2026 @ EMNLP 2026)
- **Tiêu đề:** *Cross-Lingual Legal QA for Vietnamese Labour Law: Retrieval, Translation, and Verifier-Guided Correction*
- **Tác giả:** Nguyen Minh Chi, Mo El-Haj, Nguyen Ha Thanh, Dawn Knight, Paul Rayson
- **Nguồn chính thức:** ACL Anthology `2026.nllp-1.21` (tr. 257+), https://aclanthology.org/2026.nllp-1.21/ | arXiv: https://arxiv.org/abs/2609.27376
- **Phương pháp & Thực nghiệm:**
  - Xây dựng bộ đánh giá song ngữ Việt–Anh gồm **231 cặp QA** về Luật Lao động Việt Nam, trong đó **75 câu** được chú thích sâu cho **5 hiện tượng suy luận pháp lý khó**.
  - So sánh truy xuất xuyên ngôn ngữ Anh→Việt: **Dense retrieval** ($R@5 = 0.358$) vượt xa learned-sparse ($R@5 = 0.032$) và nhỉnh hơn hybrid nhẹ; vị trí đặt bước dịch thuật không tạo khác biệt có ý nghĩa thống kê với chỉ số faithfulness tự động.
  - Đề xuất **Verifier-Guided Correction** tách câu trả lời thành từng mệnh đề (claim decomposition), kiểm tra tính truy tới được của trích dẫn (citation reachability), suy luận tương thích (entailment) và sửa mâu thuẫn; đồng thời đề xuất **6 chẩn đoán faithfulness tự động** (*citations, modality, exceptions, procedures, conclusions, evidential support*).
- **Kết quả & Hạn chế đã công bố (Bằng chứng trực tiếp cho Gap G1 & G2):**
  - Cơ chế Verifier giúp tăng khả năng bảo toàn trích dẫn thêm **+0.022 đến +0.034**, nhưng **không tạo ra cải thiện đáng tin cậy ở các chiều đánh giá còn lại**.
  - Đánh giá con người chỉ ra **độ lệch giữa chỉ số tự động và cảm nhận chuyên môn**, đồng thời phơi bày điểm yếu cốt lõi của pipeline: **thiếu tính đầy đủ của quy trình pháp lý (*procedural completeness*) và bỏ sót các điều kiện/bước bắt buộc theo luật**.
  - Không có Knowledge Graph quan hệ văn bản, không lọc hiệu lực theo mốc thời gian (`event_date`), không xử lý có cấu trúc câu hỏi thiếu dữ kiện.

---

### 1.2. [P02] Zerui Chen et al. (ACL 2026 Main — Long Papers)
- **Tiêu đề:** *LegalGraphRAG: Multi-Agent Graph Retrieval-Augmented Generation for Reliable Legal Reasoning*
- **Tác giả:** Zerui Chen, Qinggang Zhang, Zhishang Xiang, Zhimin Wei, Linfeng Gao, Xiao Huang, Zhihong Zhang, Jinsong Su
- **Nguồn chính thức:** ACL 2026 Vol. 1, `2026.acl-long.1738` (tr. 37455–37484), https://aclanthology.org/2026.acl-long.1738/ | GitHub: https://github.com/XMUDeepLIT/LegalGraphRAG
- **Phương pháp & Thực nghiệm:**
  - Giải quyết 2 nút thắt của GraphRAG phẳng: dữ liệu pháp lý đa tầng (tình tiết vụ việc vs điều luật vs nguyên tắc tư pháp) và suy luận thiếu minh bạch.
  - Đề xuất **Hierarchical Legal Graph (HLG)** + kiến trúc **3 tác tử (Multi-Agent)**: *Researcher* (truy xuất ứng viên từ đồ thị), *Auditor* (kiểm toán tính hợp lệ đối chiếu văn bản gốc), *Adjudicator* (tổng hợp phán quyết).
  - Đánh giá trên các benchmark luật hình sự Trung Quốc (**CAIL2018**, **CMDL** — dự đoán tội danh, điều luật áp dụng, mức án); backbone mặc định **`Qwen3-8B`**, embedding **`BGE-M3`**, xây đồ thị bằng `GPT-4o-mini`; so sánh với Naive RAG, G-retriever, RAPTOR, LightRAG, HippoRAG2.
  - **Kết quả Ablation đáng chú ý:** Bỏ cấu trúc phân cấp đồ thị làm tụt hiệu năng **~7.2%**, và bỏ tác tử *Auditor* làm giảm mạnh cả độ chính xác lẫn khả năng truy vết.
- **Hạn chế so với bài toán của ta (Bằng chứng cho Gap G3 & tính khác biệt kiến trúc):**
  - Tập trung vào **luật hình sự / dự đoán bản án Trung Quốc**, không phải bài toán tư vấn tuân thủ đa điều kiện của **Luật Lao động Việt Nam**.
  - **Đồ thị tĩnh (static graph):** không mô hình hóa khoảng thời gian hiệu lực `[effective_from, effective_to]` trên nút/cạnh để xử lý các đợt sửa đổi văn bản theo ngày sự việc `event_date`.
  - Chi phí dựng đồ thị (`GPT-4o-mini`) và số lượt gọi LLM đa tác tử lớn; không thiết kế bảng kiểm chứng điều kiện bắt buộc & cờ thiếu dữ kiện (`MISSING_INFO`) tối ưu cho mô hình gọn nhẹ **`Qwen3-4B`**.
  - *Điểm cộng củng cố stack của ta:* Việc ACL 2026 sử dụng `BGE-M3` và họ `Qwen3` cho thấy lựa chọn công nghệ (`BGE-M3` + `Qwen3-4B`) hoàn toàn theo sát chuẩn hiện đại của cộng đồng.

---

### 1.3. [P03] Vuong T. Pham & Minh Phan (DS Journal, Jan 2026)
- **Tiêu đề:** *Integrating Knowledge Graph with Retrieval-Augmented Generation for Vietnamese Legal Question Answering*
- **Tác giả:** Vuong T. Pham, Minh Phan (Trường Đại học Sài Gòn, Việt Nam)
- **Nguồn chính thức:** *DS Journal of Digital Science and Technology*, Vol. 5, No. 1, tr. 1–13, 01/2026 | DOI: https://doi.org/10.59232/DST-V5I1P101
- **Phương pháp & Thực nghiệm:**
  - Xây dựng **Document-Aware Knowledge Graph** phản ánh đúng cấu trúc phân cấp văn bản quy phạm pháp luật Việt Nam (`Document → Chapter → Section → Article → Clause → Point`) kết hợp quan hệ tham chiếu chéo.
  - Dùng hàm xếp hạng lai (hybrid ranking kết hợp độ tương đồng ngữ nghĩa và độ tin cậy đồ thị) + constrained prompting để ép trích dẫn đến cấp điều khoản.
  - Đánh giá trên 3 lĩnh vực luật Việt Nam (*Luật Giao dịch điện tử, Luật Đất đai, Luật Lao động*), đạt **85,7% Answer Accuracy**, vượt vượt trội BM25 (62,3%) và pure LLM (71,5%).
- **Hạn chế & Ý nghĩa định vị:**
  - Chứng minh **chỉ xây dựng GraphRAG tĩnh cho pháp luật Việt Nam không còn đủ mới** về mặt khoa học.
  - Hệ thống hoạt động trên snapshot luật tĩnh (không xử lý phiên bản hiệu lực theo `event_date`), sinh câu trả lời một lượt không có vòng kiểm chứng điều kiện/ngoại lệ bắt buộc và không xử lý tình huống thiếu dữ kiện.

---

### 1.4. [P04] Thi Vuong Pham et al. (Scientific Journal of Computer Science, Mar 2026) *(Mới phát hiện trong `P1.1`)*
- **Tiêu đề:** *A Self-Reflection Mechanism for Reducing Hallucination in Vietnamese Legal Question Answering Systems*
- **Tác giả:** Thi Vuong Pham, Nguyet Minh Phan, Bao Quynh Cao, Cong Phuc Truong, Thanh Duy Nguyen, Minh Vy Tien, Ngoc Son Nguyen (Trường Đại học Sài Gòn — công trình nối tiếp trực tiếp từ **P03**)
- **Nguồn chính thức:** *Scientific Journal of Computer Science*, Vol. 2, No. 1, tr. 72–80, 03/2026 | DOI: https://doi.org/10.64539/sjcs.v2i1.2026.380
- **Phương pháp & Thực nghiệm:**
  - Tập trung trực tiếp vào **Luật Lao động Việt Nam** với đồ thị tri thức gồm **18 văn bản pháp luật, 489 khái niệm pháp lý, 1.876 quan hệ, 3.245 bộ ba (triplets)** và **200 câu hỏi kiểm thử**.
  - Bổ sung cơ chế **Self-Reflection** (vòng lặp *generate–evaluate–refine*, trung bình **1,8 vòng/câu**) đánh giá bản nháp bằng điểm lai giữa mức độ khớp ngữ cảnh ngữ nghĩa ($\alpha = 0.4$) và độ tự tin chuẩn hóa sigmoid của mô hình ($\beta = 0.6$).
  - Kết quả: nâng độ chính xác Luật Lao động từ **81,5% lên 86,7%** và giảm tỷ lệ ảo giác (hallucination) từ **18,7% xuống 9,3%**.
- **Hạn chế được chính tác giả ghi nhận & Khoảng trống so với CT-LegalRAG:**
  - **Chính tác giả thừa nhận trong bài báo:**
    1. Điểm tự tin nội tại + khớp ngữ nghĩa vẫn có thể **bỏ sót các mâu thuẫn logic tinh vi** → cần cơ chế kiểm chứng suy luận (entailment/condition verifier) chặt chẽ hơn.
    2. Hành vi của hệ thống trước **câu hỏi mơ hồ, đa mục đích hoặc đối nghịch (ambiguous/multi-intent)** chưa được kiểm thử sâu.
    3. Vòng lặp tạo thêm độ trễ (~1,8 lần).
  - **Khác biệt bản chất với CT-LegalRAG:** P04 đánh giá chất lượng câu trả lời ở mức tổng thể (coarse-grained self-reflection) trên tập văn bản tĩnh, **không** có:
    - Bộ lọc hiệu lực theo thời gian (`event_date`) cho các mốc sửa đổi 2025–2026 (Luật Việc làm 38/2013 vs 74/2025, NĐ 337/2025, VBHN 18/2026).
    - Cơ chế **phân rã điều kiện bắt buộc & ngoại lệ cấm** (Graph-guided Decomposition) để đảm bảo không bỏ sót Điều 37 hay thời hạn báo trước.
    - **Condition–Evidence Matrix** và **Consistency Guard** xác định để tự động từ chối kết luận vội khi người dùng cung cấp thiếu dữ kiện (`MISSING_INFO`).

---

### 1.5. Tổng kết rút ra sau Chặng 1 (`P1.1`): Vì sao CT-LegalRAG vẫn có chỗ đứng khoa học sắc nét?

Khi đặt cả 4 bài báo 2026 cạnh nhau, bức tranh trở nên cực kỳ rõ ràng:
- **P03** đã giải quyết bước dựng KG phân cấp cho luật VN (85,7%).
- **P04** đã giải quyết bước giảm hallucination tổng thể trên Luật Lao động VN bằng Self-Reflection (86,7%), nhưng thừa nhận vẫn lọt lỗi logic tinh vi và câu hỏi mơ hồ.
- **P01** (NLLP 2026) chứng minh ngay cả khi có claim-level citation verifier cho Luật Lao động VN, **tính đầy đủ về quy trình & điều kiện bắt buộc vẫn còn yếu** dưới mắt chuyên gia.
- **P02** (ACL 2026) chứng minh đồ thị phân cấp + kiểm toán bằng chứng hiệu quả cho suy luận pháp lý, nhưng chỉ làm trên đồ thị tĩnh của luật hình sự Trung Quốc với chi phí multi-agent cao.

$\implies$ **Điểm giao chưa ai giải quyết đồng thời (Sweet Spot của CT-LegalRAG):**
> **Kết hợp (1) Truy xuất đồ thị có nhận thức hiệu lực thời gian (`event_date` mốc 2025–2026) + (2) Phân rã điều kiện bắt buộc & ngoại lệ cấm có hướng dẫn đồ thị + (3) Kiểm chứng ma trận Điều kiện–Bằng chứng & Consistency Guard (kể cả khi thiếu dữ kiện) cho bài toán Chấm dứt HĐLĐ Việt Nam trên mô hình gọn nhẹ `Qwen3-4B`.**

---

## 2. Khảo sát theo 4 Trụ cột Nghiên cứu (Thực hiện tiếp ở Chặng 2: `P1.2`–`P1.3`)

### Trụ cột A: Legal RAG & Vietnamese Legal QA (Mục tiêu: 10–12 bài)
- [ ] Tổng hợp chuỗi cuộc thi & bài báo ALQAC (2021–2026) về truy xuất và hỏi đáp pháp luật Việt Nam.
- [ ] Tổng hợp các công trình Legal RAG mới (2024–2026) đánh giá hallucination và citation grounding (LegalBench-RAG, ...).
- *Tóm tắt xu hướng & hạn chế chung:* `TODO (P1.4)`

### Trụ cột B: Legal Knowledge Graph & GraphRAG (Mục tiêu: 8–12 bài)
- [x] Đã phân tích sâu **P02 (LegalGraphRAG, ACL 2026)** và **P03 (Pham & Phan, DS Journal 2026)**.
- [ ] Bổ sung 6–10 bài về Ontology pháp luật (ELI, Akoma Ntoso), HippoRAG2 / LightRAG / G-retriever trong miền luật.
- *Tóm tắt xu hướng & hạn chế chung:* `TODO (P1.4)`

### Trụ cột C: Temporal Information Retrieval & Temporal Legal Reasoning (Mục tiêu: 8–12 bài)
- [ ] Phân biệt các dạng bài toán thời gian: *Point-in-time validity* (tại ngày $t$), *Temporal comparison* (trước vs sau sửa đổi), *Implicit temporal reasoning*.
- [ ] Tổng hợp 8–12 bài về Temporal RAG, Temporal KGQA, và quản lý phiên bản/sửa đổi văn bản pháp luật.
- *Tóm tắt xu hướng & hạn chế chung:* `TODO (P1.4)`

### Trụ cột D: Condition-aware Statutory Reasoning & Evidence Verification (Mục tiêu: 8–12 bài)
- [x] Đã phân tích sâu **P01 (Nguyen et al., NLLP 2026)** và **P04 (Pham et al., SJCS Mar 2026)**.
- [ ] Bổ sung 6–10 bài về Statutory Reasoning có điều kiện & ngoại lệ (SARA, ConditionalQA, LegalBench), Self-RAG, Corrective RAG (CRAG), và xử lý câu hỏi thiếu dữ kiện (underspecified QA).
- *Tóm tắt xu hướng & hạn chế chung:* `TODO (P1.4)`
