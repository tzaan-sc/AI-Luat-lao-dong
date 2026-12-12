# 03. So sánh Công trình Liên quan & Ma trận Khoảng trống (Research Gap Matrix)

> **Trạng thái:** Hoàn chỉnh (Gate 1 — tổng hợp **14 công trình tiêu biểu nhất** trong 37 bài đã khảo sát, đối chiếu trực diện với **CT-LegalRAG**).  
> **Quy ước:** `✅` có thiết kế & thực nghiệm rõ ràng; `⚠️` đề cập một phần / gián tiếp / khác miền; `❌` không giải quyết.

---

## 1. Bảng so sánh Related Work (14 Công trình Tiêu biểu across 4 Pillars)

| Công trình | Năm / Venue | Trụ cột | Luật VN | Graph phân cấp | Hiệu lực theo thời gian (`t`) | Phân rã Điều kiện (C1) | Phát hiện Ngoại lệ (C3) | Kiểm chứng Trích dẫn / Hallu | Kiểm chứng Độ bao phủ Điều kiện | Xử lý Thiếu dữ kiện (`MISSING_INFO`) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **[P01] Nguyen et al. (VN Labour QA)** | 2026 / NLLP | D | ✅ *(LĐ)* | ❌ | ❌ | ❌ | ⚠️ *(diagnostic)* | ✅ *(+0.022–0.034)* | ❌ *(human eval yếu)* | ❌ |
| **[P02] Chen et al. (LegalGraphRAG)** | 2026 / ACL | B | ❌ *(TQ)* | ✅ *(HLG)* | ❌ | ❌ | ❌ | ✅ *(Auditor)* | ❌ | ❌ |
| **[P03] Pham & Phan (VN KG+RAG)** | 2026 / DSJ | B | ✅ | ✅ *(Doc-KG)* | ❌ | ❌ | ❌ | ⚠️ *(prompt)* | ❌ | ❌ |
| **[P04] Pham et al. (VN Self-Reflection)** | 2026 / SJCS | D | ✅ *(LĐ)* | ✅ *(Graph)* | ❌ | ❌ | ❌ | ✅ *(hallu 18.7→9.3%)* | ❌ *(lọt lỗi logic)* | ❌ *(chưa test mơ hồ)* |
| **[P05] Nguyen et al. (ViLegalExpert)** | 2026 / arXiv | A | ✅ | ❌ | ❌ | ❌ | ❌ | ⚠️ *(evidence)* | ❌ | ❌ |
| **[P10] Magesh et al. (Hallucination-Free?)** | 2025 / JELS | A | ❌ *(Mỹ)* | ❌ | ⚠️ *(audit)* | ❌ | ❌ | ✅ *(audit 17–33%)* | ❌ | ⚠️ *(false premise)* |
| **[P13–P14] ALQAC 2024–2025** | 2024–25 / IEEE | A | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **[P15] Pham et al. (Ontology Legal KG)** | 2026 / Informatica | B | ✅ | ✅ *(Ontology)* | ❌ | ⚠️ *(rule KG)* | ❌ | ⚠️ | ❌ | ❌ |
| **[P17–P18] LightRAG / HippoRAG 2** | 2024–25 / ICML | B | ❌ | ⚠️ *(open-IE)* | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **[P21–P22] Martim (SAT-Graph RAG & Agents)** | 2025 / arXiv | C | ❌ *(Brazil)* | ✅ *(LRMoo)* | ✅ *(CTV)* | ❌ | ❌ | ✅ *(provenance)* | ❌ | ❌ |
| **[P24–P25] TG-RAG / T-GRAG** | 2025 / arXiv | C | ❌ | ⚠️ *(general)* | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **[P30–P31] SARA / ConditionalQA** | 2020–22 / TACL | D | ❌ | ❌ | ❌ | ⚠️ *(cond. ans)* | ✅ *(rules)* | ❌ | ⚠️ *(cond. F1)* | ✅ *(unmet conds)* |
| **[P34] Yan et al. (CRAG)** | 2024 / arXiv | D | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ *(corrective)* | ❌ | ❌ |
| **[P37] Kirichenko et al. (AbstentionBench)** | 2025 / arXiv | D | ❌ | ❌ | ⚠️ *(outdated)* | ❌ | ❌ | ❌ | ❌ | ✅ *(benchmark)* |
| **CT-LegalRAG (Đề xuất)** | **2026–2027** | **A–D** | **✅ *(LĐ)*** | **✅ *(Temporal KG)*** | **✅ *(`[from, to]`)*** | **✅ *(Graph-guided)*** | **✅ *(`EXCEPTION_OF`)*** | **✅ *(Post-check)*** | **✅ *(Cond-Ev Matrix)*** | **✅ *(Consistency Guard)*** |

---

## 2. Ma trận Khoảng trống Nghiên cứu (Research Gap Matrix)

| Mã Gap | Khoảng trống nghiên cứu | Bằng chứng trích dẫn từ 37 bài báo | Tác động thực tế trong bài toán Chấm dứt HĐLĐ VN | Giải pháp của CT-LegalRAG | Chỉ số chứng minh |
|---|---|---|---|---|---|
| **G1** | **Thiếu độ bao phủ điều kiện pháp lý bắt buộc & quy trình** | `P01` (NLLP 2026) chứng minh verifier tăng bảo toàn trích dẫn nhưng human eval vẫn ghi nhận thiếu sót về *procedural completeness* & điều kiện bắt buộc; `P04` (SJCS 2026) thừa nhận self-reflection vẫn lọt mâu thuẫn logic tinh vi; `P31` (ConditionalQA) & `P07` (ViLegalNLI) cho thấy LLM suy giảm mạnh trên điều kiện ràng buộc. | Dẫn đúng Điều 36 BLLĐ nhưng quên kiểm tra thời hạn báo trước theo loại HĐ, quy chế đánh giá hoàn thành công việc, hoặc nghĩa vụ thanh toán (Điều 48) → tư vấn sai pháp luật. | **C1:** Graph-guided Condition Decomposition phân rã tình huống thành tập điều kiện bắt buộc $C$ + truy vấn con riêng biệt từng điều kiện. | `Condition Coverage`, `Answer Accuracy` |
| **G2** | **Bỏ sót ngoại lệ cấm & phán bừa khi câu hỏi thiếu dữ kiện** | `P01` chỉ dùng ngoại lệ ở mức chẩn đoán hậu kỳ; `P03`, `P04`, `P15` không mô hình hóa cạnh ngoại lệ `EXCEPTION_OF`; `P04` ghi nhận cần kiểm thử sâu câu hỏi mơ hồ; **`P37` (AbstentionBench 2025) & `P36` (TACL 2025)** chứng minh ngay cả reasoning LLM vẫn thất bại khi cần từ chối phán quyết trên câu thiếu dữ kiện. | Quên kiểm tra Điều 37 (mang thai, nuôi con <12 tháng, ốm đau...) dẫn tới cho phép sa thải trái luật; hoặc tự bịa loại hợp đồng khi người dùng hỏi mơ hồ. | **C3:** Cạnh `EXCEPTION_OF` trên Neo4j + **Condition–Evidence Matrix** (`SATISFIED` / `VIOLATED` / `MISSING_INFO`) + vòng truy xuất sửa lỗi (lấy cảm hứng từ `P34` CRAG) + **Consistency Guard** xác định. | `Exception Coverage`, `Answer Accuracy` (đặc biệt trên `Q3_exception` & `is_underspecified`) |
| **G3** | **Đồ thị & truy xuất luật Việt Nam còn tĩnh, thiếu hiệu lực theo thời gian (`event_date`)** | Tất cả hệ thống luật VN hiện có (`P01`, `P03`, `P04`, `P05`, `P12`–`P15`) đều là snapshot tĩnh; ngay cả `P02` (ACL 2026) cũng dùng đồ thị tĩnh. Hướng Temporal Legal KG mới nhất (`P21` SAT-Graph RAG & `P22` Deterministic Legal Agents, 2025) mới chỉ áp dụng cho tái dựng nguyên văn luật liên bang Brazil, chưa kết hợp phân tích điều kiện tình huống Luật Lao động VN. | Năm 2026 có hàng loạt mốc chuyển giao thực tế: Luật Việc làm `74/2025` thay `38/2013` từ `01/01/2026` (đổi điều kiện hưu & rút chờ BHTN 15→10 ngày); NĐ `337/2025` về chấm dứt HĐLĐ điện tử từ `01/01/2026`; Luật Dân số `113/2025` sửa Điều 139 BLLĐ tăng nghỉ thai sản con thứ 2 lên 7 tháng từ `01/07/2026`. | **C2:** Temporal Legal Knowledge Graph gắn `[effective_from, effective_to]`, `AMENDS`, `REPLACES` trên cả nút và cạnh + Hybrid Temporal Retrieval lọc theo `event_date` (hỗ trợ cả truy vấn so sánh 2 mốc ngày). | `Temporal Accuracy`, `Recall@K` (nhóm `Q5_temporal` & `Q6_compare`) |
| **G4** | **Thiếu benchmark Luật Lao động VN chuẩn hóa cấu trúc điều kiện–ngoại lệ–thời gian & đánh giá trên mô hình nhẹ** | `P01` (231 câu) thiên về cross-lingual EN–VI; `P04` (200 câu) và `P05` (ViLegalExpert) không có nhãn cấu trúc `required_conditions`, `applicable_exceptions`, `event_date` 2025–2026 hay cờ `is_underspecified`; `P35` (RAGAS) thiếu thước đo bao phủ điều kiện; `P02` dựa vào `Qwen3-8B` + `GPT-4o-mini` dựng đồ thị. | Không thể đo định lượng xem hệ thống *kiểm tra đủ điều kiện/ngoại lệ & đúng phiên bản luật* hay chỉ đoán trúng bề mặt; khó triển khai với tài nguyên hạn chế. | **C4:** Bộ Benchmark Chấm dứt HĐLĐ VN (180–240 câu, 6 nhóm + câu thiếu dữ kiện, 2 góc nhìn NLĐ & NSDLĐ) với ground truth cấu trúc + đánh giá hiệu năng/độ trễ trên **`Qwen3-4B`** (`P20`). | Thống kê dataset + Cohen's Kappa + tương quan Human Eval + Latency |

---

## 3. Checklist Gate 1 (Hoàn tất)
- [x] Đã xác minh thông tin chi tiết, DOI/link gốc, kết quả và hạn chế của 4 bài báo mỏ neo 2026 (`P01`–`P04`) và tải đủ 13 PDF cốt lõi.
- [x] Đã tổng hợp 37 bài báo (đủ 4 trụ cột A–D) vào `papers_tracker.csv` & `references.bib`, và đưa 14 công trình tiêu biểu nhất vào Bảng 1.
- [x] Mọi tuyên bố khoảng trống (`G1`–`G4`) đều có trích dẫn học thuật cụ thể đã xác minh qua ACL Anthology / arXiv API / DOI.
