# HƯỚNG DẪN CHI TIẾT PHASE 1: LITERATURE REVIEW & CHỐT RESEARCH GAP

> **Thời lượng dự kiến:** 2–3 tuần *(có thể nén còn 7–10 ngày nếu làm tập trung mỗi ngày 2–3 tiếng)*  
> **Đối chiếu lộ trình:** `ROADMAP.md` (mục `PHASE 1`: `P1.1` → `P1.6` + **Gate 1**)  
> **Nguyên tắc vàng:** **CHƯA CODE PIPELINE CHÍNH Ở PHASE 1.** Toàn bộ đầu ra của Phase 1 nằm trong thư mục `docs/`.

---

## 1. Hiểu đơn giản: Phase 1 làm gì và tại sao không code ngay?

Nếu coi đề tài nghiên cứu giống như xây một sản phẩm mới, thì **Phase 1 là bước khảo sát toàn bộ công trình người đi trước đã làm** (đặc biệt là 3 bài báo năm 2026 rất gần đề tài của mình) để trả lời thuyết phục 3 câu hỏi mà hội đồng/người chấm chắc chắn sẽ hỏi:

1. **Người khác đã làm đến đâu rồi?** *(Đặc biệt: đã có người làm Vietnamese Labour QA năm 2026 và GraphRAG cho luật VN năm 2026 rồi!)*
2. **Họ vẫn còn lỗ hổng nào chưa giải quyết triệt để?** *(Research Gap — phải có bằng chứng trích dẫn từ chính bài báo của họ, không đoán mò!)*
3. **Phương pháp CT-LegalRAG của mình giải quyết lỗ hổng đó như thế nào và đo bằng chỉ số nào để chứng minh tốt hơn?**

---

## 2. Mẹo đọc bài báo khoa học KHÔNG bị ngợp (Phương pháp 3 Lượt)

Bạn **không cần** đọc từng chữ từ đầu đến cuối cho cả 30–50 bài báo tiếng Anh! Hãy áp dụng cách đọc **3 lượt (Three-Pass Method)**:

- **Lượt 1 — Lọc nhanh (5–10 phút/bài, áp dụng cho tất cả 30–50 bài):**
  - Đọc: **Title → Abstract → đoạn cuối Introduction (liệt kê đóng góp) → nhìn Hình kiến trúc → đọc Conclusion**.
  - Mục tiêu: Biết bài này giải quyết bài toán gì, thuộc trụ cột nào (`A/B/C/D`), có đáng đọc sâu không.
- **Lượt 2 — Đọc tìm khoảng trống (20–30 phút/bài, áp dụng cho ~15–20 bài sát nhất):**
  - Đọc kỹ: **Dataset & Metrics**, **Bảng kết quả chính**, và đặc biệt mục **Limitations / Error Analysis / Future Work** *(đây là "mỏ vàng" để trích dẫn làm Research Gap!)*.
- **Lượt 3 — Đọc kỹ kỹ thuật (45–60 phút/bài, chỉ áp dụng cho 3–5 bài "mỏ neo"):**
  - Đọc kỹ **Methodology** để học cách họ thiết kế đồ thị, prompt, baseline và ablation study.

---

## 3. Kế hoạch từng bước nhỏ (`P1.1` → `P1.6`)

*(Gợi ý nhánh Git trước khi bắt đầu chỉnh sửa tài liệu Phase 1: `git checkout -b docs/phase1-literature-review`)*

---

### Bước P1.1 — Mổ xẻ 3 bài báo "Mỏ neo" năm 2026 *(Ngày 1–3 — Quan trọng nhất!)*

Đây là 3 công trình năm 2026 gần hướng nghiên cứu của bạn nhất. Bạn cần tải PDF toàn văn (từ ACL Anthology / arXiv / DS Journal) và trả lời đúng các câu hỏi kiểm tra dưới đây:

| Bài báo | Câu hỏi BẮT BUỘC phải trả lời sau khi đọc full PDF |
|---|---|
| **P01 — Nguyen Minh Chi et al. (NLLP 2026)**<br>*Cross-Lingual Legal QA for Vietnamese Labour Law: Retrieval, Translation, and Verifier-Guided Correction* | 1. Bộ 231 câu QA của họ có link tải công khai (GitHub/HuggingFace) không?<br>2. 75 câu "suy luận pháp lý khó" gồm những loại hiện tượng nào?<br>3. Verifier của họ hoạt động ra sao? Chính xác câu nào trong bài báo xác nhận Verifier chưa giải quyết tốt *tính đầy đủ quy trình & điều kiện bắt buộc*?<br>4. Họ có xét **hiệu lực theo thời gian (mốc 2026)** và **ngoại lệ Điều 37** không? |
| **P02 — Zerui Chen et al. (ACL 2026)**<br>*LegalGraphRAG: Multi-Agent Graph Retrieval-Augmented Generation for Reliable Legal Reasoning* | 1. Đồ thị phân cấp của họ gồm loại nút/cạnh nào?<br>2. 3 agent (Researcher, Auditor, Adjudicator) gọi LLM bao nhiêu lần cho 1 câu hỏi? Họ dùng LLM cỡ bao nhiêu B (70B/GPT-4o hay 4B–8B)?<br>3. Đồ thị của họ là **đồ thị tĩnh** hay có **hiệu lực theo thời gian (`effective_from/to`)**?<br>4. Họ có cơ chế kiểm chứng **độ bao phủ điều kiện/ngoại lệ** và xử lý **câu hỏi thiếu dữ kiện** không? |
| **P03 — Vuong T. Pham & Minh Phan (DS Journal, Jan 2026)**<br>*Integrating Knowledge Graph with Retrieval-Augmented Generation for Vietnamese Legal Question Answering* | 1. Bộ test đạt **85,7%** của họ gồm bao nhiêu câu, chia bao nhiêu câu cho Luật Lao động? Câu hỏi là tra cứu đơn giản hay tình huống đa điều kiện?<br>2. Ontology đồ thị của họ có cạnh `EXCEPTION_OF` hoặc `AMENDS` kèm ngày hiệu lực không?<br>3. Họ có đo `Condition Coverage`, `Exception Coverage`, hay `Temporal Accuracy` không? |

- **Đầu ra bắt buộc (Deliverable P1.1):**
  - Cập nhật phần mục 1 của `docs/02_literature_review.md` (thay các chỗ `*(cần xác minh)*` bằng số liệu/trích dẫn thật từ PDF).
  - Cập nhật 3 dòng `P01`, `P02`, `P03` trong `docs/literature/papers_tracker.csv` sang trạng thái `Read_Full`.

---

### Bước P1.2 — Tìm & gom 30–50 bài báo theo 4 Trụ cột *(Ngày 4–7)*

#### Công cụ tìm kiếm miễn phí nên dùng
1. **ACL Anthology** (`aclanthology.org`) — nguồn chuẩn nhất cho NLP & NLLP Workshop (2022–2026).
2. **Semantic Scholar** (`semanticscholar.org`) — xem được ngay bài nào trích dẫn bài nào (Snowballing cực nhanh!).
3. **Google Scholar** (`scholar.google.com`) — dễ bấm nút trích dẫn `"` để lấy BibTeX ngay.
4. **arXiv** (`arxiv.org`) — cập nhật nhanh các bài mới 2025–2026.

#### Chiến lược "Bóng tuyết" (Snowballing) để gom 30 bài nhanh nhất
- **Bước 1 (Backward Snowballing):** Mở mục **References / Related Work** của 3 bài P01, P02, P03 → nhặt ra ngay ~15–20 bài báo nền tảng mà chính họ trích dẫn!
- **Bước 2 (Keyword Search):** Dùng bộ từ khóa dưới đây tìm thêm cho đủ 4 trụ cột (mỗi trụ cột 8–12 bài):

| Trụ cột | Mục tiêu số bài | Bộ từ khóa tìm kiếm (copy dán lên Google Scholar / Semantic Scholar) |
|---|---:|---|
| **A. Legal RAG & Vietnamese Legal QA** | 10–12 bài | `"Vietnamese legal question answering" RAG`, `"ALQAC" Vietnamese legal retrieval`, `"LegalBench-RAG"`, `"Vietnamese statutory law retrieval"`, `"citation faithfulness" legal RAG` |
| **B. Legal Knowledge Graph & GraphRAG** | 8–12 bài | `"LegalGraphRAG"`, `"legal knowledge graph" RAG statutory`, `"ontology" "knowledge graph" legal QA`, `"hierarchical" statute graph retrieval` |
| **C. Temporal IR & Temporal Legal RAG** | 8–12 bài | `"temporal RAG" OR "time-aware RAG"`, `"temporal knowledge graph" question answering`, `"point-in-time" legal retrieval OR statutory`, `"legal amendment" retrieval OR "temporal validity" law` |
| **D. Condition-aware Reasoning & Verification** | 8–12 bài | `"statutory reasoning" condition exception LLM`, `"ConditionalQA" OR "SARA" statutory reasoning`, `"Self-RAG" OR "Corrective RAG" verification`, `"verifier" legal hallucination completeness` |

#### Tiêu chí sàng lọc nhanh (Nên giữ vs Nên bỏ)
- ✅ **Giữ lại:** Bài từ năm **2022–2026** (trừ các bài kinh điển như SARA 2020, ConditionalQA 2022, BM25/RAG 2020), đăng ở hội nghị/tạp chí uy tín (ACL, EMNLP, NAACL, NLLP, ICAIL, JURIX, SIGIR, CIKM, AAAI, arXiv có thực nghiệm rõ ràng).
- ❌ **Bỏ qua:** Bài quá chung chung ("Chatbot luật dùng ChatGPT không có đánh giá định lượng"), bài không nêu rõ dataset/metrics, hoặc blog không qua phản biện.

---

### Bước P1.3 — Điền bảng `papers_tracker.csv` & lưu BibTeX *(Ngày 8–10)*

Với mỗi bài đã chọn (tối thiểu **30 bài**, đẹp nhất là **35–45 bài**):
1. Lưu BibTeX chuẩn vào `docs/literature/references.bib` (hoặc quản lý qua Zotero + Better BibTeX rồi xuất ra file này).
2. Điền 1 dòng vào `docs/literature/papers_tracker.csv` *(có thể mở trực tiếp bằng Excel / VS Code extension Edit CSV)*:
   - Cột quan trọng nhất cần điền kỹ:
     - `pillar`: ghi đúng 1 trong 4 mã `A_Legal_RAG_VN`, `B_Legal_GraphRAG`, `C_Temporal_IR`, `D_Verification_QA`.
     - `handles_vn_law`, `handles_graph`, `handles_temporal`, `handles_conditions_exceptions`: điền `Yes` / `Partial` / `No`.
     - `limitations_and_future_work`: ghi ít nhất **1 hạn chế cụ thể** bài báo gặp phải.
     - `relevance_score`: chấm từ `1` đến `5` (chọn các bài `4–5` điểm để đưa vào bảng so sánh ở `P1.4`).

- **Đầu ra bắt buộc (Deliverable P1.3):**
  - `docs/literature/papers_tracker.csv` có ít nhất 30 dòng đầy đủ.
  - `docs/literature/references.bib` có đầy đủ BibTeX tương ứng.

---

### Bước P1.4 — Tổng hợp `02_literature_review.md` & `03_research_gap_matrix.md` *(Ngày 11–13)*

#### Cách viết `docs/02_literature_review.md` chuẩn học thuật
- **KHÔNG** viết kiểu liệt kê rời rạc: *"Bài 1 làm A. Bài 2 làm B. Bài 3 làm C."*
- **HÃY** tổng hợp theo **4 Trụ cột (A, B, C, D)**, mỗi trụ cột viết theo khung 3 ý:
  1. *Hướng tiếp cận phổ biến hiện nay là gì?* (gom 3–5 bài cùng kỹ thuật vào một nhóm).
  2. *Kết quả nổi bật đã đạt được?* (VD: GraphRAG cho luật VN đã đạt 85,7%, Verifier giữ trích dẫn tốt hơn...).
  3. *Khoảng trống / giới hạn chung của cả nhóm là gì?* (dẫn chứng cụ thể từ các bài vừa đọc).

#### Cách hoàn thiện `docs/03_research_gap_matrix.md`
- Chọn **10–15 công trình tiêu biểu nhất** (`relevance_score = 4–5`) đưa vào **Bảng 1 (Related Work Comparison Matrix)**.
- Đối chiếu kỹ từng ô `✅ / ⚠️ / ❌` — hàng cuối cùng là **CT-LegalRAG** sẽ cho thấy rõ sự khác biệt nằm ở **giao điểm của 3 trục**:
  1. Hiệu lực pháp luật theo thời gian (`event_date`)
  2. Phân rã điều kiện bắt buộc (`C1`) & Kiểm chứng độ bao phủ điều kiện/ngoại lệ (`C3`)
  3. Xử lý câu hỏi tình huống thiếu dữ kiện trong pháp luật lao động Việt Nam.
- Cập nhật trích dẫn cụ thể cho 4 khoảng trống **`G1`–`G4`** trong Bảng 2.

---

### Bước P1.5 — Chốt Phạm vi (`01_research_scope.md`) & Phương pháp (`04_research_questions_and_method.md`) *(Ngày 14–16)*

1. **Rà soát pháp lý mốc 12/2026 trong `docs/01_research_scope.md`:**
   - Tra nhanh trên `vbpl.moj.gov.vn` / `congbao.chinhphu.vn` để xác nhận:
     - Các điều khoản cụ thể nào trong **Bộ luật Lao động 45/2019/QH14** bị sửa đổi trong **18/VBHN-VPQH** (12/02/2026) bởi Luật `71/2025`, `113/2025`, `124/2025`.
     - **Nghị định 145/2020/NĐ-CP** có nghị định sửa đổi nào liên quan đến chấm dứt HĐLĐ tính đến 12/2026 không.
     - Những điểm khác biệt nổi bật giữa **Luật Việc làm 38/2013** và **74/2025** về điều kiện hưởng trợ cấp thất nghiệp khi chấm dứt HĐLĐ.
     - Quy định về giao kết/chấm dứt HĐLĐ điện tử tại **Nghị định 337/2025/NĐ-CP**.
   - Ghi rõ những nội dung này vào `01_research_scope.md` để sang Phase 2 tải đúng văn bản không bị sót!
2. **Kiểm định lại `RQ1–RQ4`, `H1–H4` và 4 đóng góp `C1–C4`** trong `docs/04_research_questions_and_method.md` dựa trên bằng chứng Literature Review vừa hoàn thành.

---

### Bước P1.6 — Chốt Thiết kế Thực nghiệm & Công thức Chỉ số (`05_experimental_design.md`) *(Ngày 17–18)*

Đọc lại toàn bộ `docs/05_experimental_design.md` và hiểu rõ cách chấm điểm cho **3 chỉ số ăn điểm nhất** của đề tài qua ví dụ minh họa:

> **Ví dụ minh họa cách tính `Condition Coverage` & `Exception Coverage`:**  
> Giả sử câu hỏi tình huống (giống `SAMPLE_001`): *Công ty đơn phương chấm dứt HĐLĐ không xác định thời hạn, đã báo trước 45 ngày, với nhân viên nữ đang nuôi con 8 tháng tuổi.*
> - Ground Truth có **2 điều kiện bắt buộc** (`C1`: Căn cứ Điều 36, `C2`: Báo trước 45 ngày) và **1 ngoại lệ cấm** (`E1`: Nuôi con dưới 12 tháng — Điều 37).
> - Nếu **Baseline M2 (Hybrid RAG)** chỉ phân tích `C1` và `C2` rồi kết luận "Đúng luật" (quên `E1`):
>   - `Condition Coverage` = 2/2 = **100%**, nhưng `Exception Coverage` = 0/1 = **0%**, `Answer Accuracy` = **0 (Sai!)**.
> - Nếu **CT-LegalRAG (M5)** phân tích đủ `C1`, `C2`, phát hiện `E1` bị vi phạm và kết luận "Trái pháp luật":
>   - `Condition Coverage` = **100%**, `Exception Coverage` = **100%**, `Answer Accuracy` = **1 (Đúng!)**.

Chốt luôn quy tắc chấm `Condition Coverage` / `Exception Coverage` (tự động + hiệu chuẩn bằng Human Evaluation trên 50 câu) trong `docs/05_experimental_design.md`.

---

## 4. Cổng kiểm soát GATE 1 (Kiểm tra trước khi sang Phase 2)

Chỉ đánh dấu xong Phase 1 khi bạn tự tin tick được hết 6 mục sau:

- [ ] Đã đọc full PDF 3 bài báo mỏ neo 2026 (`P01`, `P02`, `P03`) và trả lời rõ ràng: *"CT-LegalRAG khác gì họ?"*.
- [ ] `docs/literature/papers_tracker.csv` có tối thiểu **30 bài báo** phủ đủ 4 trụ cột A, B, C, D + đầy đủ BibTeX trong `docs/literature/references.bib`.
- [ ] `docs/02_literature_review.md` và `docs/03_research_gap_matrix.md` đã hoàn chỉnh, mọi khoảng trống đều có trích dẫn học thuật.
- [ ] `docs/01_research_scope.md` đã chốt rõ ranh giới In-Scope / Out-of-Scope và danh sách văn bản luật cập nhật đến 12/2026.
- [ ] `docs/04_research_questions_and_method.md` đã chốt `RQ1–RQ4`, `H1–H4`, `C1–C4` và sơ đồ 5 module.
- [ ] `docs/05_experimental_design.md` đã chốt M1–M5, Ablation Study, 9 chỉ số và kế hoạch Human Evaluation.

---

## 5. Cách phối hợp nhanh giữa bạn và AI trong Phase 1

Để Phase 1 vừa **nhanh** vừa **hiểu sâu thật sự** (tránh tình trạng AI bịa tài liệu):
1. **Bước `P1.1` (3 bài 2026):** Bạn có thể nhờ mình tìm link tải/tóm tắt chi tiết 3 bài 2026 trước, hoặc nếu bạn tải được file PDF về (cho vào 1 thư mục riêng ngoài Git), đưa mình đọc cùng để trích chính xác từng con số và câu trích dẫn `Limitations`!
2. **Bước `P1.2–P1.3` (gom 30–50 bài):** Chúng ta làm theo **từng trụ cột một** (hôm nay Trụ cột A ~10 bài, mai Trụ cột B ~10 bài, rồi C, rồi D) — mỗi bài đều kiểm tra có thật trên web/ACL Anthology/arXiv rồi mới đưa vào `papers_tracker.csv` và `references.bib`.
3. **Bước `P1.4–P1.6`:** Mình hỗ trợ tổng hợp bảng so sánh và chuẩn hóa văn phong khoa học trong `docs/`, bạn đọc duyệt và phản biện lại từng mục để nắm chắc 100% khi bảo vệ.
