# LỘ TRÌNH TRIỂN KHAI NGHIÊN CỨU CHI TIẾT — CT-LegalRAG

> **Đề tài:** Nghiên cứu và phát triển hệ thống hỏi đáp pháp luật lao động Việt Nam dựa trên **CT-LegalRAG (Condition-aware Temporal Legal RAG)**  
> **Phạm vi thực nghiệm:** Chấm dứt hợp đồng lao động (cả góc nhìn Người lao động & Người sử dụng lao động — Option C)  
> **Mốc cập nhật pháp lý:** Tháng 12/2026  
> **Nguyên tắc thực hiện:** Làm theo kiểu nghiên cứu khoa học nghiêm túc — **Kiểm chứng Research Gap trước → Dữ liệu chuẩn → Baseline công bằng → Đề xuất cải tiến → Ablation & Phân tích lỗi → Demo & Viết báo cáo**.

---

## Tổng quan lộ trình (7 Giai đoạn)

| Giai đoạn | Tên giai đoạn | Thời lượng dự kiến | Cổng kiểm soát (Milestone Gate) |
|---|---|---:|---|
| **Phase 0** | Chuẩn bị môi trường & hạ tầng nghiên cứu | 3–5 ngày | `check_env.py` pass toàn bộ (Python, Qdrant, Neo4j, MLflow, LLM endpoint) |
| **Phase 1** | Literature Review & Chốt Research Gap *(Ưu tiên #1)* | 2–3 tuần | **Gate 1:** Hoàn tất 5 tài liệu nền tảng trong `docs/` + 30–50 paper |
| **Phase 2** | Thu thập Corpus Pháp luật & Xây dựng Benchmark | 2–3 tuần | **Gate 2:** Corpus sạch + Legal Graph trên Neo4j + Benchmark chia Dev/Test |
| **Phase 3** | Hệ thống Đánh giá & 4 Mô hình Baseline (M1–M4) | 2 tuần | **Gate 3:** Bảng kết quả M1–M4 tái lập được trên MLflow + Error Analysis sơ bộ |
| **Phase 4** | Phát triển Phương pháp đề xuất CT-LegalRAG (M5) | 3–4 tuần | **Gate 4:** Hoàn chỉnh 5 module CT-LegalRAG, tối ưu trên tập Dev |
| **Phase 5** | Thực nghiệm Toàn diện, Ablation & Phân tích Lỗi | 2 tuần | **Gate 5:** Kết quả Test đầy đủ, Ablation Study, kiểm định thống kê & Human Eval |
| **Phase 6** | Ứng dụng Demo (FastAPI + React) & Viết Báo cáo | 2–3 tuần | **Gate 6:** Demo chạy mượt + Hoàn thiện Báo cáo/Bài báo + Slide bảo vệ |

*(Tổng thời lượng chuẩn: **14–18 tuần**. Nếu cần rút gọn trong 10–12 tuần, ưu tiên giữ nguyên chất lượng Phase 1, 2, 4, 5 và tinh gọn giao diện Phase 6.)*

---

## Lưu ý phần cứng thực tế (Đã kiểm tra máy hiện tại)

Máy hiện tại có **32 GB RAM**, **AMD Radeon 780M iGPU**, **Python 3.11.9**, **`uv` 0.12.6**, **Node.js v22.18**, **Docker 29.8** và **chưa có GPU NVIDIA rời**. Do đó cần cấu hình chiến lược chạy mô hình hợp lý ngay từ đầu:

1. **Qdrant + Neo4j + MLflow:** Chạy local qua `docker compose up -d` cực kỳ thoải mái trên 32 GB RAM.
2. **LLM (`Qwen3-4B`):** Thiết kế code gọi qua giao diện **OpenAI-compatible API** (`LLM_BASE_URL` trong `.env`) để linh hoạt chuyển đổi không cần sửa code:
   - *Khi dev/debug từng câu ở local:* Chạy **Ollama** (`ollama pull qwen3:4b`) hoặc `llama.cpp` server (bản lượng tử hóa `Q4_K_M` hoặc `Q8_0`, tốn ~3–5 GB RAM).
   - *Khi chạy thực nghiệm hàng loạt (200+ câu × 5 baselines × ablation):* Dùng **vLLM** trên Google Colab / Kaggle / Cloud GPU (như T4/L4/A10G) hoặc API tương thích Qwen3-4B (FP16/BF16 chuẩn học thuật để báo cáo chính xác phiên bản model).
3. **Embedding (`BGE-M3`) & Reranker (`BGE-Reranker-v2-m3`):** Chạy batch tạo vector một lần trên Colab/GPU rồi lưu cache, hoặc chạy CPU local khi số lượng điều khoản nhỏ (~500–1.500 khoản/điểm trong phạm vi chấm dứt HĐLĐ chạy CPU vẫn nhanh).

---

## PHASE 0: Chuẩn bị môi trường & Hạ tầng nghiên cứu (3–5 ngày)

### Mục tiêu
Khởi tạo đầy đủ công cụ, kiểm tra kết nối cơ sở dữ liệu và thống nhất quy trình làm việc khoa học (versioning, logging, không leak dữ liệu).

### Các bước chi tiết
- [x] **P0.1 — Cấu hình biến môi trường**
  - Sao chép `.env.example` thành `.env`, điền mật khẩu Neo4j và thông tin endpoint LLM.
  - *Deliverable:* File `.env` đã cấu hình (không commit lên Git).
- [x] **P0.2 — Cài đặt môi trường Python với `uv`**
  - Chạy `uv sync` để cài thư viện nền tảng. Khi đến Phase 3 mới cài thêm nhóm nặng (`uv sync --extra retrieval --extra eval`).
  - *Deliverable:* Thư mục `.venv/` tạo thành công, import được `ct_legalrag`.
- [x] **P0.3 — Khởi chạy hạ tầng Docker (Qdrant, Neo4j, MLflow)**
  - Mở Docker Desktop, chạy `docker compose up -d`.
  - Truy cập kiểm tra 3 giao diện: Qdrant (`:6333/dashboard`), Neo4j (`:7474`), MLflow (`:5000`).
  - *Deliverable:* Cả 3 container ở trạng thái `Up (healthy)`.
- [x] **P0.4 — Thiết lập kênh chạy `Qwen3-4B`**
  - Chọn 1 phương án dev local (cài Ollama + `ollama run qwen3:4b`) và 1 phương án chạy batch đánh giá (Colab/Cloud GPU với vLLM phục vụ `Qwen/Qwen3-4B`). *(Đã cấu hình thành công Kaggle GPU T4 x2 + vLLM + Cloudflare Tunnel HTTP/2).*
  - Cập nhật `LLM_BASE_URL`, `LLM_MODEL` vào `.env`.
  - *Deliverable:* Gọi thử được 1 prompt tiếng Việt trả về JSON hợp lệ.
- [x] **P0.5 — Chạy kiểm tra sức khỏe môi trường**
  - Chạy `uv run python scripts/check_env.py`.
  - *Deliverable:* Tất cả mục kiểm tra (Python, Qdrant, Neo4j, MLflow, LLM) báo `OK`.
- [ ] **P0.6 — Quy ước Git & quản lý tài liệu**
  - Thiết lập quy tắc nhánh (`main` ổn định, `docs/*`, `data/*`, `feat/*`, `exp/*`) và cài Zotero / Mendeley để quản lý trích dẫn BibTeX ngay từ bài báo đầu tiên.
  - *Deliverable:* Kho lưu trữ BibTeX (`docs/literature/references.bib`) sẵn sàng.

---

## PHASE 1: Literature Review & Chốt Research Gap (2–3 tuần — ƯU TIÊN SỐ 1)

> ⚠️ **TUYỆT ĐỐI CHƯA CODE PIPELINE CHÍNH Ở GIAI ĐOẠN NÀY.** Mọi thiết kế ở Phase 2–4 phải đứng trên bằng chứng từ các công trình đã công bố.

### Mục tiêu
Đọc sâu 30–50 bài báo, đặc biệt kiểm chứng 3 công trình năm 2026 sát đề tài nhất, lập Research Gap Matrix có bằng chứng và chốt chính xác 3–4 Research Questions.

### Các bước chi tiết
- [x] **P1.1 — Đọc kỹ 3+1 bài báo "mỏ neo" (Anchor Papers) năm 2026** *(Đã hoàn thành — phát hiện thêm bài P04 ĐH Sài Gòn 03/2026)*
  1. *Nguyen Minh Chi et al. (NLLP 2026 @ EMNLP 2026)* — **Cross-Lingual Legal QA for Vietnamese Labour Law: Retrieval, Translation, and Verifier-Guided Correction** (`2026.nllp-1.21` / `arXiv:2609.27376`, 231 câu QA, 75 câu suy luận khó).
  2. *Zerui Chen et al. (ACL 2026 Main)* — **LegalGraphRAG: Multi-Agent Graph Retrieval-Augmented Generation for Reliable Legal Reasoning** (`2026.acl-long.1738`, CAIL2018/CMDL, Qwen3-8B, BGE-M3).
  3. *Vuong T. Pham & Minh Phan (DS Journal, Jan 2026)* — **Integrating Knowledge Graph with Retrieval-Augmented Generation for Vietnamese Legal Question Answering** (DOI `10.59232/DST-V5I1P101`, 85.7% accuracy).
  4. *Thi Vuong Pham et al. (SJCS, Mar 2026)* — **A Self-Reflection Mechanism for Reducing Hallucination in Vietnamese Legal Question Answering Systems** (DOI `10.64539/sjcs.v2i1.2026.380`, 200 câu Luật Lao động VN, 81.5%→86.7%, hallucination 18.7%→9.3%).
  - *Deliverable:* Tóm tắt chi tiết 4 bài trong `docs/02_literature_review.md`, bảng so sánh `docs/03_research_gap_matrix.md`, `docs/literature/papers_tracker.csv` và `references.bib`.

- [x] **P1.2 — Tìm kiếm và thu thập 30–50 bài báo theo 4 trụ cột** *(Đã xác minh 37 bài qua ACL Anthology, arXiv API & DOI: 11 bài A, 7 bài B, 9 bài C, 10 bài D)*
  - Tìm trên ACL Anthology, Google Scholar, Semantic Scholar, arXiv, NLLP Workshop (2022–2026), ICAIL, JURIX:
    - *Nhóm A (11 bài):* Legal RAG, Vietnamese Legal QA & Retrieval (ALQAC 2023–2025, ViLegalExpert 2026, VLegal-Bench, ViLegalNLI, LegalBench-RAG, Magesh 2025, BGE-M3, Qwen3).
    - *Nhóm B (7 bài):* Legal Knowledge Graph & GraphRAG (LegalGraphRAG ACL 2026, Pham & Phan 2026, Informatica 2026, Microsoft GraphRAG, LightRAG, HippoRAG 2, G-Retriever).
    - *Nhóm C (9 bài):* Temporal Information Retrieval, Temporal RAG & Temporal Legal Reasoning (SAT-Graph RAG, Deterministic Legal Agents, Zep, TG-RAG, T-GRAG, STAR-RAG, ChronoRAG, MRAG, IA-RAG).
    - *Nhóm D (10 bài):* Condition-aware / Rule-based Legal Reasoning, Statutory Reasoning & Verification (NLLP 2026 VN Labour QA, SJCS 2026 Self-Reflection, SARA, ConditionalQA, LegalBench, Self-RAG, CRAG, RAGAS, Abstention Survey, AbstentionBench).
  - *Deliverable:* 37 bài đã lưu BibTeX (`docs/literature/references.bib`) và tải sẵn PDF nhóm cốt lõi (`docs/literature/pdfs/`).

- [x] **P1.3 — Đọc sâu & điền bảng theo dõi `docs/literature/papers_tracker.csv`** *(Đã hoàn thiện đủ 37 dòng có phương pháp, dataset, kết quả & hạn chế cụ thể)*
  - Chọn 20–25 bài cốt lõi đọc kỹ phần *Methodology, Experiments, Limitations, Future Work*.
  - Điền đủ các cột trong `papers_tracker.csv` (mỗi bài không chỉ tóm tắt mà phải chỉ ra **1 hạn chế có trích dẫn**).
  - *Deliverable:* File `papers_tracker.csv` có 37 dòng hoàn chỉnh.

- [x] **P1.4 — Hoàn thiện `docs/02_literature_review.md` và `docs/03_research_gap_matrix.md`** *(Hoàn thành tổng hợp 37 bài theo 4 trụ cột + bảng so sánh 14 công trình tiêu biểu)*
  - Phân nhóm các công trình theo ma trận so sánh các chiều: *Vietnamese Law / Multi-article / Knowledge Graph / Temporal Validity / Condition Decomposition / Exception Checking / Evidence Verification / Underspecified Queries*.
  - Chỉ rõ khoảng trống giao nhau giữa 3 trục: **(1) Temporal Validity + (2) Condition & Exception Coverage + (3) Vietnamese Labor Law**.
  - *Deliverable:* Bảng Related Work Comparison & Research Gap Matrix hoàn chỉnh.

- [x] **P1.5 — Chốt `docs/01_research_scope.md` và `docs/04_research_questions_and_method.md`** *(Đã xác minh 4 mốc chuyển giao hiệu lực 2021–2026 + chốt RQ1–RQ4, H1–H4, C1–C4)*
  - Chốt rõ ranh giới phạm vi: Những chủ đề nằm **IN-SCOPE** (Điều 34–48 BLLĐ, Điều 137 & Điều 139 sửa đổi theo Luật 113/2025 hiệu lực 01/07/2026, Điều 7–8 NĐ 145/2020, Luật Việc làm 38/2013 vs 74/2025 Điều 38–39, NĐ 337/2025 Điều 9) và **OUT-OF-SCOPE**.
  - Chốt 4 câu hỏi nghiên cứu (`RQ1–RQ4`) gắn trực tiếp với giả thuyết (`H1–H4`) và kiểm định lại 4 đóng góp dự kiến (`C1–C4`).
  - *Deliverable:* Tài liệu Scope, RQs và Kiến trúc chi tiết CT-LegalRAG.

- [x] **P1.6 — Chốt thiết kế thực nghiệm & định nghĩa toán học các chỉ số (`docs/05_experimental_design.md`)** *(Đã chốt M1–M5, 7 biến thể Ablation, 9 chỉ số, Paired Bootstrap/McNemar & Human Eval 50 câu)*
  - Định nghĩa công thức chính xác cho **Condition Coverage**, **Exception Coverage**, **Temporal Accuracy**, **Citation Accuracy**, **Answer Accuracy**, **Faithfulness**.
  - Quy định rõ giao thức chấm tự động (Rubric-based Atomic Evaluator không tự chấm) và giao thức Human Evaluation (Blind A/B 50 câu, Cohen's Kappa).
  - *Deliverable:* Tài liệu `docs/05_experimental_design.md` đã chốt.

- [x] **✅ GATE 1 — Tự phản biện trước khi sang Phase 2** *(Đạt chuẩn — đã có bằng chứng cứng từ 37 bài báo & 4 công trình mỏ neo 2026)*
  - Trả lời trôi chảy câu hỏi của hội đồng: *"Đã có NLLP 2026, LegalGraphRAG ACL 2026, Vietnamese KG+RAG 2026 và Self-Reflection ĐH Sài Gòn 03/2026 rồi, vậy đóng góp mới thực sự của bạn nằm ở đâu và đo bằng chỉ số nào?"*

---

## PHASE 2: Thu thập Corpus Pháp luật & Xây dựng Bộ Benchmark (2–3 tuần)

### Mục tiêu
Xây dựng kho văn bản pháp luật lao động chuẩn xác theo thời gian, dựng đồ thị tri thức trên Neo4j và tạo bộ Benchmark tình huống có đáp án cấu trúc chất lượng cao.

### Các bước chi tiết
- [ ] **P2.1 — Thu thập văn bản gốc chính thống**
  - Tải toàn văn (DOCX/HTML/PDF chuẩn) từ **vbpl.moj.gov.vn** và **congbao.chinhphu.vn**, lưu vào `data/raw/` kèm file manifest ghi rõ nguồn, ngày tải, số hiệu, ngày ban hành, ngày hiệu lực:
    1. **Bộ luật Lao động 45/2019/QH14** (bản gốc hiệu lực 01/01/2021).
    2. **Văn bản hợp nhất 18/VBHN-VPQH** (ngày 12/02/2026 — hợp nhất BLLĐ cùng các sửa đổi từ Luật 71/2025/QH15, 113/2025/QH15, 124/2025/QH15...).
    3. Các điều khoản sửa đổi gốc của các luật sửa đổi BLLĐ để ghi chính xác **ngày có hiệu lực riêng từng điều sửa đổi** (VD: hiệu lực 01/01/2026 vs 01/07/2026).
    4. **Nghị định 145/2020/NĐ-CP** (hướng dẫn thi hành BLLĐ — đặc biệt các điều về chấm dứt HĐLĐ, trợ cấp thôi việc, thời gian báo trước cho ngành nghề đặc thù) + các nghị định sửa đổi liên quan (nếu có đến 12/2026).
    5. **Luật Việc làm 38/2013/QH13** (hiệu lực đến hết 31/12/2025) và **Luật Việc làm 74/2025/QH15** (hiệu lực từ 01/01/2026) — phần liên quan trợ cấp thất nghiệp, điều kiện hưởng khi chấm dứt HĐLĐ.
    6. **Nghị định 337/2025/NĐ-CP** (hiệu lực từ 01/01/2026 — giao kết, chấm dứt và quản lý HĐLĐ điện tử).
    7. *(Tùy chọn mở rộng mốc thời gian)* **Bộ luật Lao động 10/2012/QH13** (các điều về chấm dứt HĐLĐ, hết hiệu lực 31/12/2020) để tăng sức mạnh cho tập test Temporal trước/sau 2021.
  - *Deliverable:* Toàn bộ file gốc trong `data/raw/` + `data/raw/corpus_manifest.csv`.

- [ ] **P2.2 — Viết bộ phân tích cấu trúc văn bản luật Việt Nam (`src/ct_legalrag/ingestion/`)**
  - Parse văn bản theo cây phân cấp: `Document -> Chapter -> Section -> Article -> Clause -> Point`.
  - Tạo ID chuẩn xác và duy nhất, ví dụ: `45-2019-QH14:v2021:Art36:Cl1:Pta`.
  - Xuất dữ liệu ra `data/processed/legal_units.jsonl` tuân thủ `data/schemas/legal_document_schema.json`.
  - Viết script kiểm tra tự động: không bị mất Điều/Khoản/Điểm, không bị lỗi font Unicode tiếng Việt.
  - *Deliverable:* `data/processed/legal_units.jsonl` + báo cáo thống kê số lượng Văn bản / Điều / Khoản / Điểm.

- [ ] **P2.3 — Gắn Temporal Metadata & Trích xuất Quan hệ Pháp lý**
  - Với mỗi đơn vị điều khoản (Article/Clause), gắn chính xác: `effective_from`, `effective_to` (`null` nếu còn hiệu lực), `status` (`active` / `amended` / `repealed`), `supersedes_id`.
  - Trích xuất các quan hệ giữa điều khoản (kết hợp Regex trích dẫn pháp lý + kiểm duyệt thủ công toàn bộ phần Chấm dứt HĐLĐ để đạt độ chính xác ~100%):
    - `AMENDS`, `REPLACES` (kèm `effective_date` trên cạnh!)
    - `GUIDES` (VD: Điều 7 NĐ 145/2020 hướng dẫn điểm d khoản 1 Điều 35 và Điều 36 BLLĐ)
    - `REFERENCES` (VD: Điều 36 dẫn chiếu Điều 37, Điều 46 dẫn chiếu Điều 34)
    - `EXCEPTION_OF` (VD: Điều 37 là ngoại lệ không được đơn phương chấm dứt của Điều 36; Khoản 2 Điều 35 là ngoại lệ không cần báo trước của Khoản 1 Điều 35)
    - `REQUIRES_CONDITION` (liên kết sự kiện pháp lý với danh mục điều kiện bắt buộc: lý do hợp pháp, thời hạn báo trước, không thuộc trường hợp cấm, nghĩa vụ thanh toán).
  - *Deliverable:* `data/processed/legal_relations.jsonl` đã được kiểm duyệt 100% ở lõi Chấm dứt HĐLĐ.

- [ ] **P2.4 — Dựng Temporal Legal Knowledge Graph trên Neo4j**
  - Viết script `src/ct_legalrag/indexing/build_graph.py` nạp nodes và edges theo `data/schemas/knowledge_graph_schema.md`.
  - Viết các truy vấn Cypher kiểm tra (sanity checks):
    - Truy vấn tất cả quy định về đơn phương chấm dứt HĐLĐ có hiệu lực tại `2025-06-01` vs `2026-08-01`.
    - Kiểm tra tìm ra đầy đủ các cạnh `EXCEPTION_OF` và `GUIDES` từ Điều 36 BLLĐ.
  - *Deliverable:* Cơ sở dữ liệu Neo4j hoàn chỉnh + bộ Cypher test queries.

- [ ] **P2.5 — Xây dựng Bộ Benchmark Chấm dứt HĐLĐ (`data/benchmark/`)**
  - Thiết kế **180–240 câu hỏi** (cân bằng giữa góc nhìn **NLĐ** và **NSDLĐ**), phân bổ theo 6 nhóm:
    1. *Tra cứu cơ bản (Simple Lookup):* ~25–30 câu
    2. *Điều kiện pháp lý bắt buộc (Mandatory Conditions):* ~35–45 câu (VD: NSDLĐ sa thải/đơn phương chấm dứt cần đủ những điều kiện nào?)
    3. *Ngoại lệ & Bảo vệ đặc biệt (Exceptions & Protected Groups):* ~35–45 câu (lao động nữ mang thai, nghỉ thai sản, nuôi con dưới 12 tháng, ốm đau đang điều trị, nghỉ hằng năm, không cần báo trước...)
    4. *Suy luận đa điều khoản / Tình huống phức hợp (Multi-hop Scenario):* ~40–50 câu (kết hợp loại HĐ + lý do + thời gian báo trước + trợ cấp thôi việc/mất việc + hậu quả chấm dứt trái luật)
    5. *Hiệu lực theo thời gian (Point-in-time Temporal):* ~25–35 câu (cùng tình huống nhưng xảy ra trước vs sau mốc `01/01/2026` hoặc `01/07/2026` hoặc `01/01/2021`, bao gồm cả HĐLĐ điện tử NĐ 337/2025 và BHTN theo Luật Việc làm 2013 vs 2025)
    6. *So sánh thay đổi pháp luật (Temporal Comparison):* ~20–30 câu (so sánh quy định cũ vs mới).
  - **Quan trọng:** Bổ sung thêm ~15–20 câu hỏi **thiếu dữ kiện (Underspecified Queries)** — nơi người dùng chưa nói rõ loại hợp đồng hoặc tình trạng thai sản, để kiểm tra xem hệ thống có biết liệt kê điều kiện còn thiếu thay vì phán đoán liều lĩnh không!
  - Mọi mẫu phải tuân thủ `data/schemas/benchmark_item_schema.json`.
  - *Deliverable:* `data/benchmark/full_benchmark.jsonl` kèm tài liệu hướng dẫn gắn nhãn (`annotation_guidelines.md`).

- [ ] **P2.6 — Kiểm định chất lượng Benchmark & Chia tập Dev / Test**
  - Rà soát chéo từng câu hỏi đối chiếu nguyên văn luật (đảm bảo `gold_citations`, `required_conditions`, `exceptions`, `event_date` chính xác 100%). Nếu có bạn học/giảng viên ngành Luật, nhờ review mẫu ngẫu nhiên 20–30% để tăng độ tin cậy khoa học.
  - Chia phân tầng (stratified split theo 6 nhóm câu hỏi & vai trò NLĐ/NSDLĐ):
    - `dev.jsonl` (25% — ~50 câu): dùng để phát triển, tinh chỉnh prompt, chọn ngưỡng.
    - `test.jsonl` (75% — ~150 câu): **KHÓA KÍN**, chỉ chạy đánh giá ở Phase 3 (Baseline cuối) và Phase 5.
  - *Deliverable:* `data/benchmark/dev.jsonl`, `data/benchmark/test.jsonl`, bảng thống kê phân bố dataset.

- [x] **✅ GATE 2 — Kiểm tra chất lượng dữ liệu**
  - Chạy script validate schema trên 100% file `legal_units.jsonl`, `legal_relations.jsonl`, `dev.jsonl`, `test.jsonl` không có lỗi.

---

## PHASE 3: Hệ thống Đánh giá & 4 Mô hình Baseline M1–M4 (2 tuần)

### Mục tiêu
Xây dựng bộ đo tự động thống nhất (có MLflow tracking) và triển khai 4 mô hình đối chứng M1–M4 công bằng để lấy số liệu gốc so sánh.

### Các bước chi tiết
- [x] **P3.1 — Xây dựng tầng Indexing dùng chung (`src/ct_legalrag/indexing/`)**
  - Index toàn bộ `legal_units.jsonl` (kèm payload metadata: `doc_id`, `article_id`, `effective_from`, `effective_to`, `status`) vào **Qdrant** bằng embedding **BGE-M3** (`BAAI/bge-m3`).
  - Xây dựng chỉ mục **BM25** có tiền xử lý tách từ tiếng Việt bằng **Underthesea** (giữ nguyên số hiệu điều luật như `Điều 36`, `145/2020/NĐ-CP`, `74/2025/QH15` bằng custom tokenizer/regex!).
  - *Deliverable:* Collection Qdrant + file chỉ mục BM25 đã sẵn sàng, truy vấn kiểm thử hoạt động tốt.

- [x] **P3.2 — Xây dựng Evaluation Harness & MLflow Logger (`src/ct_legalrag/evaluation/`)**
  - Cài đặt 9 chỉ số đo thống nhất cho mọi mô hình:
    1. `Recall@K` (K = 5, 10) — so khớp trên `gold_citations` (mức Điều & Khoản).
    2. `MRR` (Mean Reciprocal Rank).
    3. `Temporal Accuracy` — tỷ lệ căn cứ truy xuất & kết luận dùng đúng phiên bản luật còn hiệu lực tại `event_date`.
    4. `Citation Accuracy` — Precision / Recall / F1 của trích dẫn điều khoản trong câu trả lời so với `gold_citations` (và tỷ lệ trích dẫn bịa/hallucinated citation).
    5. `Condition Coverage` — tỷ lệ các `required_conditions` trong Ground Truth được mô hình đề cập và phân tích chính xác.
    6. `Exception Coverage` — tỷ lệ các `applicable_exceptions` trong Ground Truth được mô hình phát hiện và xét đến.
    7. `Answer Accuracy` — độ chính xác của kết luận pháp lý cuối cùng (Đúng/Sai/Có điều kiện/Thiếu thông tin).
    8. `Faithfulness` — mức độ câu trả lời bám sát văn bản truy xuất được (tích hợp RAGAS / DeepEval hoặc NLI verifier).
    9. `Latency` (giây/câu) & `Token Usage`.
  - Mọi lần chạy tự động log lên **MLflow** (hyperparameters, git commit hash, metrics tổng và metrics theo từng nhóm câu hỏi, file JSON lưu chi tiết từng câu trả lời).
  - *Deliverable:* Pipeline `eval_runner.py` chạy được end-to-end với 1 mock model.

- [x] **P3.3 — Triển khai & chạy Baseline M1: Naive RAG**
  - Dense retrieval đơn thuần (Qdrant + BGE-M3, top-k = 5) → nhồi trực tiếp vào Qwen3-4B với prompt QA cơ bản. Không lọc thời gian, không rerank, không graph.
  - *Deliverable:* Kết quả M1 trên `dev` và `test` đã log MLflow.

- [x] **P3.4 — Triển khai & chạy Baseline M2: Hybrid RAG**
  - Kết hợp Dense (Qdrant BGE-M3) + Sparse (BM25 Underthesea) bằng Reciprocal Rank Fusion (RRF) → Rerank bằng **BGE-Reranker-v2-m3** (top-20 → top-5) → Qwen3-4B.
  - *Deliverable:* Kết quả M2 trên `dev` và `test` đã log MLflow.

- [x] **P3.5 — Triển khai & chạy Baseline M3: GraphRAG (Static)**
  - Từ top-k điều khoản của M2, mở rộng 1–2 hop trên Neo4j theo các quan hệ `REFERENCES`, `GUIDES`, `EXCEPTION_OF` (chưa lọc hiệu lực theo thời gian) → rerank/chọn ngữ cảnh → Qwen3-4B.
  - *Deliverable:* Kết quả M3 trên `dev` và `test` đã log MLflow.

- [x] **P3.6 — Triển khai & chạy Baseline M4: Temporal RAG**
  - Trích xuất `event_date` từ câu hỏi (nếu không nêu mặc định là ngày hiện tại của mốc thực nghiệm `2026-12-10`) → áp dụng Temporal Filter (`effective_from <= event_date <= effective_to`) trên Qdrant + Neo4j → Qwen3-4B (chưa có Condition Decomposition & Verification).
  - *Deliverable:* Kết quả M4 trên `dev` và `test` đã log MLflow.

- [x] **P3.7 — Phân tích lỗi sơ bộ (Preliminary Error Analysis) của M1–M4 trên tập Dev**
  - Mở các câu sai của M1–M4 trên tập `dev`, phân loại nguyên nhân lỗi:
    - Trích nhầm luật hết hiệu lực (M1–M3 cao, M4 giảm mạnh).
    - Dẫn đúng Điều chính (VD: Điều 36) nhưng **bỏ sót điều kiện báo trước** hoặc **bỏ sót ngoại lệ cấm chấm dứt (Điều 37)** (kỳ vọng M1–M4 vẫn còn yếu ở đây!).
    - Câu hỏi thiếu dữ kiện nhưng model tự suy đoán bừa.
  - *Deliverable:* Notebook `notebooks/01_baseline_error_analysis.ipynb` làm bằng chứng động lực cho thiết kế M5.

- [x] **✅ GATE 3 — Hoàn tất Baselines**
  - Có bảng so sánh M1–M4 đầy đủ trên MLflow, không thay đổi tập Test hay metric sau bước này.

---

## PHASE 4: Phát triển Phương pháp Đề xuất — CT-LegalRAG / M5 (3–4 tuần)

### Mục tiêu
Hiện thực hóa 5 module của **CT-LegalRAG**, tập trung tối ưu hai đóng góp cốt lõi **C1 (Condition Decomposition)** và **C3 (Condition & Exception Verification)** cùng hỗ trợ mạnh từ **C2 (Hybrid Temporal Graph Retrieval)**.

### Các bước chi tiết
- [x] **P4.1 — Module 1: Query Understanding (`src/ct_legalrag/reasoning/query_understanding.py`)**
  - Dùng Qwen3-4B (Structured Output JSON + Pydantic validation) trích xuất từ câu hỏi tự nhiên:
    - `actor_role`: `employee` | `employer` | `both`
    - `legal_event`: loại sự kiện (VD: `employer_unilateral_termination`, `employee_unilateral_termination`, `disciplinary_dismissal`, `probation_termination`, `contract_expiration`, `severance_allowance`, `unemployment_benefit`, `electronic_contract_termination`, `temporal_comparison`)
    - `event_date`: ngày xảy ra sự việc chuẩn ISO `YYYY-MM-DD` (hoặc khoảng thời gian/hai mốc ngày nếu là câu so sánh; đánh dấu `is_date_explicit: bool`)
    - `extracted_facts`: danh sách sự kiện thực tế người dùng đã cung cấp (loại hợp đồng, số ngày báo trước, lý do, tình trạng thai sản/ốm đau, thời gian làm việc...)
  - Viết unit tests trên tập `dev` để đạt độ chính xác trích xuất `event_date` và `legal_event` > 95%.
  - *Deliverable:* Module Query Understanding + báo cáo độ chính xác trích xuất trên `dev`.

- [x] **P4.2 — Module 2: Legal Condition Extraction & Decomposition — Đóng góp C1 (`src/ct_legalrag/reasoning/condition_extractor.py`)**
  - Từ kết quả Module 1 + khung tri thức điều kiện trong Legal Graph (hoặc legal rule schema của nhóm sự kiện), phân rã bài toán thành:
    1. **Danh sách điều kiện bắt buộc cần kiểm tra** (`required_conditions`, VD: C1-Căn cứ hợp pháp, C2-Thời hạn báo trước, C3-Thủ tục/hình thức thông báo, C4-Nghĩa vụ thanh toán/trợ cấp).
    2. **Danh sách ngoại lệ / nhóm bảo vệ cần rà soát** (`potential_exceptions`, VD: E1-Mang thai/nghỉ thai sản/nuôi con <12 tháng, E2-Đang điều trị ốm đau/TNLĐ, E3-Đang nghỉ hằng năm, E4-Cán bộ công đoàn, E5-Trường hợp miễn báo trước).
    3. **Các truy vấn con (Sub-queries)** tương ứng từng điều kiện và ngoại lệ.
  - Thử nghiệm 2 cách (trên `dev`) để chọn hoặc kết hợp:
    - *Prompt-based Zero/Few-shot Decomposition* (LLM tự phân rã)
    - *Graph-guided Decomposition* (truy vấn các nút `Condition` / `Exception` gắn với `legal_event` trong Neo4j rồi kết hợp LLM tinh chỉnh theo ngữ cảnh cụ thể). *(Hướng Graph-guided thường giúp model nhỏ như Qwen3-4B ổn định hơn rất nhiều!)*
  - *Deliverable:* Module Condition Extractor + so sánh 2 chiến lược trên tập `dev`.

- [x] **P4.3 — Module 3: Hybrid Temporal Graph Retrieval — Đóng góp C2 (`src/ct_legalrag/retrieval/ct_retriever.py`)**
  - Với câu hỏi chính và từng sub-query điều kiện/ngoại lệ:
    1. Chạy **Hybrid Search** (Qdrant BGE-M3 + BM25 Underthesea) có gắn **Temporal Filter** tại `event_date` (nếu câu hỏi so sánh 2 mốc `t1`, `t2`, chạy song song 2 lát cắt thời gian!).
    2. Hợp nhất kết quả bằng RRF + **BGE Reranker**.
    3. Chạy **Temporal-aware Graph Expansion** trên Neo4j: chỉ đi qua các cạnh `GUIDES`, `REFERENCES`, `EXCEPTION_OF`, `AMENDS` có hiệu lực tại `event_date`.
    4. Gắn nhãn mỗi đoạn bằng chứng theo điều kiện/ngoại lệ mà nó phục vụ (`condition_id -> evidence_chunks`).
  - *Deliverable:* Module Hybrid Temporal Graph Retriever + đánh giá `Recall@K` và `Temporal Accuracy` trên `dev`.

- [x] **P4.4 — Module 4: Condition & Exception Verification — Đóng góp C3 (`src/ct_legalrag/reasoning/verifier.py`)**
  - Xây dựng **Condition-Evidence Matrix**: với từng điều kiện bắt buộc và từng ngoại lệ, dùng Qwen3-4B đối chiếu `extracted_facts` với `evidence_chunks` có hiệu lực tại `event_date`, xuất trạng thái có cấu trúc:
    - `SATISFIED` (đủ dữ kiện và thỏa mãn luật)
    - `VIOLATED` (vi phạm quy định luật)
    - `MISSING_INFO` (người dùng chưa cung cấp dữ kiện để kết luận điều kiện này)
    - `NOT_APPLICABLE` (không áp dụng cho tình huống)
    - Kèm `supporting_article_id` bắt buộc lấy đúng từ danh sách evidence đã truy xuất (chặn bịa trích dẫn!).
  - **Cơ chế truy xuất bổ sung (Corrective Retrieval Loop):** Nếu một điều kiện hoặc ngoại lệ quan trọng không tìm thấy bằng chứng pháp lý phù hợp (`evidence_missing = True`), tự động kích hoạt tối đa 1 vòng truy xuất bổ sung nhắm riêng vào điều kiện bị thiếu đó.
  - **Kiểm tra nhất quán (Consistency Guard):** Nếu có bất kỳ ngoại lệ cấm nào ở trạng thái `VIOLATED` (VD: sa thải lao động nữ đang mang thai), hệ thống bắt buộc gắn cờ kết luận là **trái pháp luật** dù các điều kiện khác thỏa mãn; nếu còn điều kiện cốt lõi là `MISSING_INFO`, hệ thống bắt buộc chuyển sang kết luận **có điều kiện / cần bổ sung thông tin**.
  - *Deliverable:* Module Verifier + Corrective Loop + Unit tests cho các ca biên (edge cases).

- [x] **P4.5 — Module 5: Structured Verified Answer Generation (`src/ct_legalrag/generation/answer_generator.py`)**
  - Nhận đầu vào là **Condition-Evidence Matrix** đã kiểm chứng (không phải raw chunks lộn xộn) để Qwen3-4B tổng hợp câu trả lời tiếng Việt rõ ràng, mạch lạc theo 5 phần:
    1. **Kết luận pháp lý** (rõ ràng: Đúng luật / Trái luật / Phụ thuộc điều kiện cần làm rõ).
    2. **Mốc thời gian & Văn bản áp dụng** (ghi rõ văn bản có hiệu lực tại ngày xảy ra sự việc).
    3. **Phân tích từng điều kiện bắt buộc** (dựa đúng vào Matrix).
    4. **Kiểm tra các trường hợp ngoại lệ & bảo vệ đặc biệt**.
    5. **Thông tin cần bổ sung (nếu có) & Danh mục căn cứ pháp lý trích dẫn chuẩn xác**.
  - Thêm bước hậu kiểm Citation Post-check: đối chiếu mọi số hiệu Điều/Khoản xuất hiện trong văn bản sinh ra với tập `evidence_chunks` để loại bỏ citation hallucination.
  - *Deliverable:* Pipeline đầy đủ **CT-LegalRAG (M5)** chạy được end-to-end.

- [x] **P4.6 — Tinh chỉnh trên tập Dev**
  - Tối ưu prompt (nhất là cho mô hình kích thước 4B như Qwen3-4B: giữ prompt ngắn gọn, tách bước nhỏ, dùng JSON schema rõ ràng, ít nhiễu), chọn `top_k`, số hop đồ thị, tham số RRF trên tập `dev`.
  - *Deliverable:* Cấu hình chốt trong `configs/experiment.yaml` (freeze toàn bộ code & prompt trước khi mở tập Test!).

---

## PHASE 5: Thực nghiệm Toàn diện, Ablation Study & Phân tích Lỗi (2 tuần)

### Mục tiêu
Chứng minh thuyết phục bằng số liệu định lượng, kiểm định thống kê và đánh giá con người rằng CT-LegalRAG vượt trội hơn các baseline, đặc biệt ở Condition Coverage, Exception Coverage và Temporal Accuracy.

### Các bước chi tiết
- [x] **P5.1 — Chạy thực nghiệm chính thức trên tập `test.jsonl` (M1 → M5)**
  - Chạy toàn bộ 5 hệ thống (M1, M2, M3, M4, M5) với cùng phiên bản LLM (`Qwen3-4B`), cùng temperature (`0.0` hoặc `0.1` cho reproducibility), cùng corpus.
  - Lưu toàn bộ predictions + logs trên MLflow và xuất bảng tổng hợp ra `experiments/results/main_results.csv`.
  - *Deliverable:* Bảng kết quả chính (Main Table) đầy đủ 9 chỉ số.

- [x] **P5.2 — Chạy Ablation Study cho CT-LegalRAG**
  - Chạy lần lượt các biến thể cắt bỏ trên tập `test.jsonl`:
    - `M5 (Full CT-LegalRAG)`
    - `M5 w/o Condition Decomposition` (bỏ C1)
    - `M5 w/o Temporal Filter` (bỏ yếu tố thời gian của C2)
    - `M5 w/o Legal Graph Expansion` (bỏ yếu tố đồ thị của C2)
    - `M5 w/o Condition & Exception Verifier` (bỏ C3)
    - `M5 w/o Corrective Retrieval Loop`
  - *Deliverable:* Bảng Ablation Study (`experiments/results/ablation_results.csv`) chứng minh đóng góp thực sự của từng thành phần.

- [x] **P5.3 — Phân tích theo 6 nhóm câu hỏi & Kiểm định ý nghĩa thống kê**
  - Tách bảng điểm theo 6 nhóm câu hỏi (Tra cứu, Điều kiện, Ngoại lệ, Đa điều khoản, Thời gian, So sánh) và theo vai trò (NLĐ vs NSDLĐ).
  - Chạy kiểm định thống kê (**Paired Bootstrap Resampling** hoặc **McNemar's test** / **Wilcoxon signed-rank test**, ngưỡng $p < 0.05$) giữa M5 với từng baseline M1–M4 để chứng minh sự cải thiện không phải ngẫu nhiên.
  - *Deliverable:* Notebook `notebooks/02_statistical_analysis.ipynb` + biểu đồ chuẩn publication (matplotlib/seaborn xuất SVG/PNG 300 DPI).

- [ ] **P5.4 — Đánh giá của con người (Human Evaluation)** *(đã xuất sẵn mẫu 30 câu ẩn danh `experiments/results/human_eval_sample_30.csv` & rubric `human_eval_protocol.md` chờ người chấm điền điểm)*
  - Lấy mẫu phân tầng 40–60 câu từ tập `test` (ưu tiên nhóm Điều kiện, Ngoại lệ, Đa điều khoản, Thời gian).
  - Che tên mô hình (blind evaluation) giữa Baseline mạnh nhất (M3 hoặc M4) và M5.
  - Chấm theo 4 tiêu chí (thang 1–5 hoặc nhị phân): *Tính đúng pháp lý, Tính đầy đủ điều kiện/ngoại lệ, Độ chính xác hiệu lực thời gian, Chất lượng trích dẫn*.
  - Tính độ đồng thuận (Cohen's Kappa) nếu có 2 người chấm, và tính tương quan (Spearman/Pearson) giữa điểm tự động và điểm người chấm để xác thực bộ đo `Condition Coverage`.
  - *Deliverable:* `experiments/results/human_eval_summary.md`.

- [x] **P5.5 — Phân tích lỗi sâu (Error Analysis) & Phân tích Chi phí/Độ trễ**
  - Chọn toàn bộ các câu M5 làm sai trên tập Test, phân loại vào cây lỗi (Error Taxonomy):
    1. Lỗi hiểu câu hỏi / trích xuất ngày sai
    2. Lỗi phân rã thiếu điều kiện
    3. Lỗi truy xuất không ra điều khoản đúng
    4. Lỗi suy luận của LLM 4B (tính sai ngày báo trước, hiểu nhầm phép phủ định)
    5. Lỗi kiểm chứng sai trạng thái điều kiện
  - Đo breakdown độ trễ (Latency) cho từng module (Module 1 → Module 5) và tổng token tiêu thụ; vẽ biểu đồ đánh đổi *Accuracy vs Latency*.
  - Chọn 3–5 Case Studies tiêu biểu (gồm cả case M5 thắng ngoạn mục và 1 case M5 còn hạn chế để thảo luận trung thực).
  - *Deliverable:* `notebooks/03_error_analysis_and_cases.ipynb`.

---

## PHASE 6: Ứng dụng Demo & Viết Báo cáo Khoa học (2–3 tuần)

### Mục tiêu
Đóng gói hệ thống thành sản phẩm demo trực quan có thể kiểm chứng căn cứ pháp lý và hoàn thiện báo cáo nghiên cứu / khóa luận / bài báo khoa học.

### Các bước chi tiết
- [x] **P6.1 — Xây dựng Backend API (`src/ct_legalrag/api/`)**
  - Xây dựng REST API bằng **FastAPI**:
    - `POST /api/v1/query`: nhận câu hỏi, tùy chọn vai trò (`employee`/`employer`/`auto`) và `event_date`, trả về câu trả lời có cấu trúc + Condition Checklist Matrix + danh sách trích dẫn kèm hiệu lực + trace đồ thị liên quan.
    - `GET /api/v1/articles/{article_id}`: xem toàn văn điều khoản và lịch sử sửa đổi theo thời gian.
    - `GET /api/v1/health`: kiểm tra trạng thái Qdrant, Neo4j, LLM.
  - Viết test API bằng `pytest` + `httpx`.
  - *Deliverable:* API chạy ổn định, có tài liệu Swagger tự động tại `/docs`.

- [x] **P6.2 — Xây dựng Frontend Demo (`frontend/` — React + TypeScript)**
  - Tạo giao diện web tối giản nhưng làm nổi bật giá trị nghiên cứu (không chỉ là khung chat trắng!):
    - Ô nhập tình huống + bộ chọn **Ngày xảy ra sự việc** + bộ chọn **Vai trò (NLĐ / NSDLĐ)**.
    - Cột trái: Câu trả lời pháp lý có cấu trúc + cảnh báo miễn trừ trách nhiệm pháp lý.
    - Cột phải (Điểm nhấn khoa học):
      - **Bảng kiểm chứng Điều kiện & Ngoại lệ** (badge xanh `Thỏa mãn` / đỏ `Vi phạm` / vàng `Thiếu thông tin`).
      - **Thẻ căn cứ pháp lý có nhãn hiệu lực** (`Hiệu lực từ ...` + link xem nguyên văn).
      - **Chế độ so sánh (Optional):** Nút bật so sánh nhanh câu trả lời của Naive RAG vs CT-LegalRAG trên cùng 1 câu hỏi khi demo bảo vệ!
  - *Deliverable:* Ứng dụng Web chạy mượt tại local.

- [x] **P6.3 — Viết Báo cáo Khoa học / Bài báo**
  - Cấu trúc chuẩn:
    1. *Tóm tắt (Abstract)*
    2. *Mở đầu (Introduction)* — bài toán thực tế, hạn chế của hệ thống hiện có, 4 đóng góp C1–C4.
    3. *Tổng quan nghiên cứu (Related Work)* — tổng hợp từ Phase 1, bảng so sánh trực diện với NLLP 2026, ACL 2026 LegalGraphRAG, DS Journal 2026.
    4. *Xây dựng Dữ liệu & Benchmark (Corpus & Benchmark Construction)* — cơ sở dữ liệu pháp luật 2026, ontology đồ thị, quy trình tạo & kiểm định benchmark.
    5. *Phương pháp đề xuất: CT-LegalRAG* — mô hình hóa toán học + sơ đồ kiến trúc 5 module + cơ chế Condition Verification & Corrective Loop.
    6. *Thiết kế & Kết quả Thực nghiệm* — M1–M5, Ablation Study, phân tích theo 6 nhóm, kiểm định thống kê, Human Evaluation, Latency.
    7. *Phân tích lỗi, Hạn chế & Đạo đức AI Pháp lý (Discussion & Limitations)* — rủi ro tư vấn sai, giới hạn mô hình 4B, hướng mở rộng toàn bộ BLLĐ.
    8. *Kết luận (Conclusion)*.
  - *Deliverable:* Bản thảo hoàn chỉnh (`docs/09_final_research_report.md` + 3 biểu đồ 300 DPI `docs/figures/*.png`).

- [x] **P6.4 — Chuẩn bị Bảo vệ & Kịch bản Demo**
  - Chuẩn bị 3 kịch bản demo trực tiếp (và quay video backup phòng mất mạng/lỗi GPU):
    - *Kịch bản 1 (Ngoại lệ ẩn):* Doanh nghiệp muốn đơn phương chấm dứt HĐLĐ đúng thời hạn báo trước nhưng NLĐ nữ đang nuôi con dưới 12 tháng tuổi → hệ thống bắt trúng ngoại lệ Điều 37.
    - *Kịch bản 2 (Hiệu lực theo thời gian):* So sánh cùng tình huống hưởng trợ cấp thất nghiệp hoặc giao kết/chấm dứt HĐLĐ điện tử vào tháng 10/2025 vs tháng 08/2026 → hệ thống chọn đúng Luật Việc làm 2013 vs 74/2025 và NĐ 337/2025.
    - *Kịch bản 3 (Thiếu dữ kiện):* Người dùng hỏi mơ hồ *"Công ty đuổi việc tôi hôm qua có đúng luật không?"* → hệ thống không phán bừa mà chỉ ra danh sách 4 điều kiện còn thiếu cần hỏi lại.
  - *Deliverable:* Dàn ý 12 slide bảo vệ & kịch bản demo chi tiết (`docs/10_defense_demo_script.md`).

---

## Checklist các cạm bẫy nghiên cứu cần tránh

1. **Rò rỉ dữ liệu (Data Leakage):** Tuyệt đối không mở `test.jsonl` để sửa prompt hay thêm luật thủ công vào hệ thống; mọi chỉnh sửa chỉ dựa trên `dev.jsonl`.
2. **Đánh giá thiên lệch:** Không dùng chính prompt của M5 để chấm điểm thiên vị cho M5; ưu tiên chỉ số có thể kiểm chứng xác định (`Recall@K`, `Citation F1`, `Temporal Accuracy`, khớp điều kiện theo rubric chuẩn) + Human Evaluation mù.
3. **Bịa trích dẫn & sai mốc hiệu lực:** Luôn xác minh nguyên văn từ `vbpl.moj.gov.vn` / `congbao.chinhphu.vn`; không tin vào trí nhớ của LLM khi lập Ground Truth cho Benchmark.
4. **Ôm đồm phạm vi:** Giữ chặt phạm vi thực nghiệm ở **Chấm dứt hợp đồng lao động** đến khi hoàn tất Phase 5; chỉ mở rộng sang tiền lương/kỷ luật lao động sau khi đã chứng minh xong phương pháp.
5. **Thay đổi mô hình giữa chừng:** Giữ cố định cùng 1 bản `Qwen3-4B`, `BGE-M3`, `BGE Reranker` cho tất cả M1–M5 và Ablation để kết quả so sánh hợp lệ về mặt khoa học.

---

## LỘ TRÌNH NÂNG CẤP & CẢI THIỆN V2.0 (PHASES 7–10)

> Sau khi hoàn tất toàn bộ Phases 0–6 (nghiên cứu + thực nghiệm M1–M5 + giao diện nền tảng **LaoĐộngAI** chạy `Gemini 3.5 Flash Lite`), lộ trình dưới đây tập trung khắc phục toàn bộ các điểm hạn chế đã nhận diện để đưa dự án từ bản nghiên cứu lên nền tảng LegalTech hoàn thiện (xem hướng dẫn chi tiết từng bước, kiến trúc & KPI tại [`huongdan-lotrinh/roadmap_nang_cap_v2.md`](huongdan-lotrinh/roadmap_nang_cap_v2.md)).
> **Lưu ý khoa học:** Giữ nguyên bất biến `data/benchmark/test.jsonl` (150 câu) và kết quả Phase 5; mọi mở rộng dữ liệu/đánh giá V2 được tách riêng.

### PHASE 7: Làm sạch Dữ liệu gốc, Đồng bộ Đồ thị & Mở rộng Corpus (1 tuần — Ưu tiên P0)
- [x] **P7.1 — Làm sạch lỗi OCR trên `legal_units.jsonl`:** Đã sửa 3.600+ lỗi dấu PDF trên 841 đơn vị (`145-2020-ND-CP` & `337-2025-ND-CP`), giữ nguyên 100% `unit_id`, xuất báo cáo `docs/data_ocr_cleanup_log.md` và dựng lại `bm25_index.pkl`.
- [x] **P7.2 — Đồng bộ Neo4j lên đầy đủ 13+ sự kiện Ontology:** Đã tái sinh `4.041` nút / `5.000` cạnh (`0` cạnh mồ côi) từ `legal_ontology_seed.yaml`, nạp Neo4j và pass toàn bộ kiểm chứng Cypher (`tests/test_graph.py`).
- [x] **P7.3 — Mở rộng Corpus v2:** Đã tải toàn văn chính thống từ `vanban.chinhphu.vn`, làm sạch OCR và phân tầng **7 văn bản mới** (**Luật BHXH `41/2024/QH15`**, **NĐ `12/2022/NĐ-CP`** xử phạt VPHC, **NĐ `74/2024/NĐ-CP`** & **NĐ `293/2025/NĐ-CP`** lương tối thiểu 2024 vs 2026, **Luật ATVSLĐ `84/2015/QH13`**, **Luật Công đoàn `50/2024/QH15`**, **NĐ `158/2025/NĐ-CP`** hướng dẫn BHXH) — nâng kho luật lên **14 văn bản / `7.202` đơn vị** hợp lệ 100%.
- [x] **P7.4 — Mở rộng Ontology tranh chấp phổ biến:** Nâng lên **19 sự kiện / 41 điều kiện / 16 ngoại lệ** (bổ sung `labor_discipline_other`, `workplace_accident_disease`, `labor_dispute_resolution`, `administrative_sanctions`, `minimum_wage_compliance`, `social_insurance_benefits`), nối `QueryUnderstanding` và nạp Neo4j (`7.292` nút / `9.308` cạnh, `0` cạnh mồ côi).

### PHASE 8: Nâng tầm Trí tuệ Truy xuất & Suy luận Pháp lý (1–2 tuần — Ưu tiên P0–P1)
- [x] **P8.1 — Bật Semantic Vector Search trên Web local:** Đã dựng chỉ mục `gemini-embedding-2` (`876` Điều hiện hành 2013–2026 × `768-dim` → `data/processed/gemini_articles_v2.npz`) và hợp nhất RRF với BM25 + Temporal Filter + Legal Graph trong `CTTemporalGraphRetriever` (`src/ct_legalrag/retrieval/semantic_v2.py`, `scripts/build_semantic_index_v2.py`).
- [x] **P8.2 — Contextual Query Rewriting đa lượt:** Đã tạo `src/ct_legalrag/reasoning/query_rewriter.py` viết lại truy vấn độc lập có ngữ cảnh hội thoại (có fallback tất định an toàn và không gộp khi đổi chủ đề mới).
- [x] **P8.3 — Bộ Công cụ Tính toán Pháp lý Tất định (`LegalCalculatorTool`):** Đã hoàn thiện `src/ct_legalrag/tools/calculator.py` + `tests/test_calculator.py` (`15/15` test biên pass) tự tính trần làm thêm giờ, lương làm thêm Điều 98, hạn báo trước ngày làm việc, trợ cấp thôi việc/mất việc làm NĐ 145 Điều 8, trần BHTN & so sánh lương tối thiểu 2025 vs 2026; hiển thị thẻ tính toán kiểm chứng trên UI.
- [x] **P8.4 — Chế độ Suy luận Nhanh vs Chuyên sâu & Dynamic Decomposition:** Đã bổ sung nút chọn `Tiêu chuẩn` (`gemini-3.5-flash-lite`) vs `Chuyên sâu` (`gemini-3.8-flash` / `gemini-4-hydrogen`) trên Composer UI, bật Dynamic On-the-Fly Decomposition (`Rule #8`) cho câu hỏi ngoài Ontology và vượt qua trọn bộ **`60/60` pytest** + **Frontend production build (`0` lỗi)**.

### PHASE 9: Nâng cấp Nền tảng Web thành Sản phẩm LegalTech Thực thụ (2 tuần — Ưu tiên P1)
- [x] **P9.1 — Tải lên & Rà soát Hợp đồng / Quyết định (PDF, DOCX, TXT):** Đã xây `src/ct_legalrag/tools/document_analyzer.py` + `POST /api/v1/documents/analyze` quét 10 nhóm điều khoản rủi ro trái BLLĐ 2019–2026, Luật BHXH 41/2024, NĐ 12/2022 & NĐ 293/2025 và nút `Rà soát HĐ` ngay trên Composer UI.
- [x] **P9.2 — Streaming Phản hồi Thời gian Thực (SSE):** Đã bổ sung `POST /api/v1/query/stream` phát 4 giai đoạn thật (`stage` → `token` → `done`) và tích hợp `api.queryStream` hỗ trợ `AbortController` dừng tức thì.
- [x] **P9.3 — Lưu trữ Server (SQLite) & Thu thập Phản hồi `👍/👎`:** Đã tạo `src/ct_legalrag/api/storage.py` (`data/app_state.db`, gitignored) với `/api/v1/sessions` và `/api/v1/feedback` (`/stats`), đồng bộ tự động từ Frontend kèm thẻ chọn lý do góp ý khi bấm `👎`.
- [x] **P9.4 — Lớp Ẩn danh Dữ liệu Nhạy cảm (PII Shield) & Xuất PDF Biên bản:** Đã xây `src/ct_legalrag/tools/pii_shield.py` tự che CCCD/CMND, SĐT, email, MST, STK, họ tên & tên công ty cục bộ trước khi gửi Cloud LLM (khôi phục khi hiển thị), nút bật `Ẩn danh PII` và chức năng `In / PDF` chuẩn biên bản tư vấn.
- [x] **P9.5 — Kiểm thử Tự động Backend & Frontend (`pytest` + `Vitest`):** Đã thêm `tests/test_phase9.py` (`65/65` pytest pass) và `frontend/src/__tests__/utils_and_sse.test.ts` (`5/5` Vitest pass, `npm run build` `0` lỗi).

### PHASE 10: Hoàn thiện Công bố Khoa học & Vận hành Bền vững (1–2 tuần — Ưu tiên P2)
- [x] **P10.1 — Hạ tầng & Công cụ Thống kê Human Evaluation Mù (P5.4):** Đã tạo [`scripts/compute_human_eval.py`](scripts/compute_human_eval.py) (tính **Cohen's Kappa** + **Spearman ρ** + giải mã A/B), xuất 2 phiếu mù [`human_eval_rater_1_blind.csv`](experiments/results/human_eval_rater_1_blind.csv) / [`human_eval_rater_2_blind.csv`](experiments/results/human_eval_rater_2_blind.csv), tạo [`human_eval_summary.md`](experiments/results/human_eval_summary.md) và cập nhật Mục 5.6 của [`docs/09_final_research_report.md`](docs/09_final_research_report.md) *(sẵn sàng nhận điểm từ 2 người chấm độc lập)*.
- [x] **P10.2 — Đánh giá Ngoài phân phối (`OOD-50`) & Cross-LLM:** Đã xây & kiểm định 100% [`data/benchmark/ood_50.jsonl`](data/benchmark/ood_50.jsonl) (`N=50` đa chủ đề 14 văn bản, 0% rò rỉ `dev`/`test`) và chạy thực nghiệm qua [`scripts/evaluate_ood_50.py`](scripts/evaluate_ood_50.py): `V2_Live_Gemini_Hybrid` (`gemini-3.5-flash-lite` + `gemini-embedding-2`) đạt **`Recall@10 = 90.3%`**, **`Temporal Acc = 100.0%`**, **`Answer Acc = 86.0%`**, **`Hallucinated Citation = 0.0%`** ([`docs/11_v2_ood_and_cross_llm_eval.md`](docs/11_v2_ood_and_cross_llm_eval.md)).
- [x] **P10.3 — Công cụ Theo dõi Cập nhật Văn bản (`Legal Update Watcher`):** Đã hoàn thiện [`scripts/check_legal_updates.py`](scripts/check_legal_updates.py) kiểm tra toàn vẹn thời gian (`7,202` đơn vị / `876/876` Điều Semantic v2, `0` lỗi), hỗ trợ `--check-remote` và sinh gói chuyển tiếp phiên bản (`v2027-01`) tự đóng `effective_to` & nối cạnh `AMENDS`.
- [x] **P10.4 — Đóng gói Docker Production & CI/CD GitHub Actions:** Đã tạo [`Dockerfile.backend`](Dockerfile.backend), [`Dockerfile.frontend`](Dockerfile.frontend), [`frontend/nginx.conf`](frontend/nginx.conf), [`docker-compose.prod.yml`](docker-compose.prod.yml), thêm **Rate-Limiting theo IP** + **Structured JSON Logging** vào FastAPI (`src/ct_legalrag/api/main.py`) và workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
