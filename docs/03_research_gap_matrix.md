# 03. So sánh Công trình Liên quan & Ma trận Khoảng trống (Research Gap Matrix)

> **Quy tắc khoa học:** Chỉ đánh dấu `✅` khi bài báo gốc thực sự thiết kế cơ chế và có thực nghiệm đo lường rõ ràng; đánh dấu `⚠️` nếu chỉ đề cập một phần/gián tiếp; đánh dấu `❌` nếu không giải quyết.  
> **Cập nhật:** Đã hoàn tất xác minh 4 công trình mỏ neo năm 2026 (`P01`–`P04`) ở Chặng 1 (`P1.1`). Các dòng tiếp theo sẽ bổ sung ở Chặng 2 (`P1.2`–`P1.3`).

---

## 1. Bảng so sánh Related Work (Related Work Comparison Matrix)

| Công trình | Năm / Venue | Luật VN | Multi-article / Graph | Hiệu lực theo thời gian (`t`) | Phân rã Điều kiện (C1) | Phát hiện Ngoại lệ (C3) | Kiểm chứng Trích dẫn / Hallucination | Kiểm chứng Độ bao phủ Điều kiện | Xử lý Thiếu dữ kiện (`MISSING_INFO`) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **[P01] Nguyen et al. (Cross-Lingual VN Labour QA)** | 2026 / NLLP | ✅ | ❌ | ❌ | ❌ | ⚠️ *(chỉ diagnostic)* | ✅ *(citation +0.022–0.034)* | ❌ *(human eval ghi nhận yếu)* | ❌ |
| **[P02] Chen et al. (LegalGraphRAG)** | 2026 / ACL Long | ❌ *(Trung Quốc)* | ✅ *(HLG)* | ❌ *(đồ thị tĩnh)* | ❌ | ❌ | ✅ *(Auditor agent)* | ❌ | ❌ |
| **[P03] Pham & Phan (VN KG+RAG)** | 2026 / DS Journal | ✅ | ✅ *(Document-aware KG)* | ❌ *(đồ thị tĩnh)* | ❌ | ❌ | ⚠️ *(constrained prompt)* | ❌ | ❌ |
| **[P04] Pham et al. (VN Labor Self-Reflection)** | 2026 / SJCS | ✅ *(Luật LĐ)* | ✅ *(Graph-RAG)* | ❌ *(đồ thị tĩnh)* | ❌ | ❌ | ✅ *(Self-Reflection: hallu 18.7→9.3%)* | ❌ *(thừa nhận lọt lỗi logic tinh vi)* | ❌ *(ghi nhận cần test câu mơ hồ)* |
| *(Bổ sung thêm 8–12 bài từ Trụ cột A–D ở P1.2–P1.3...)* | | | | | | | | | |
| **CT-LegalRAG (Đề xuất)** | **2026–2027** | **✅ *(Luật LĐ)*** | **✅ *(Temporal KG)*** | **✅ *(`[from, to]`)*** | **✅ *(Graph-guided)*** | **✅ *(`EXCEPTION_OF`)*** | **✅ *(Post-check + Matrix)*** | **✅ *(Condition-Evidence Matrix)*** | **✅ *(Consistency Guard)*** |

---

## 2. Ma trận Khoảng trống Nghiên cứu (Research Gap Matrix)

| Mã Gap | Vấn đề tồn tại | Bằng chứng đã xác minh từ các công trình năm 2026 | Hệ quả trong bài toán Chấm dứt HĐLĐ VN | Giải pháp đề xuất trong CT-LegalRAG | Chỉ số chứng minh |
|---|---|---|---|---|---|
| **G1** | **Thiếu độ bao phủ điều kiện pháp lý bắt buộc & quy trình** | **P01 (NLLP 2026)** chứng minh verifier bảo toàn trích dẫn (+0.022–0.034) nhưng không cải thiện rõ các chiều khác; đánh giá con người vẫn chỉ ra điểm yếu về *procedural completeness* và thiếu điều kiện pháp lý bắt buộc. **P04 (SJCS 2026)** thừa nhận điểm tự tin nội tại + khớp ngữ nghĩa vẫn có thể bỏ sót mâu thuẫn logic tinh vi. | Trả lời đúng Điều 36 BLLĐ nhưng bỏ sót điều kiện thời hạn báo trước theo loại HĐ, quy chế đánh giá hoàn thành công việc, hoặc nghĩa vụ thanh toán tại Điều 48 → tư vấn sai thực tế. | **C1:** Graph-guided Condition Decomposition phân rã sự kiện thành tập điều kiện bắt buộc $C$ + truy vấn con riêng từng điều kiện. | `Condition Coverage`, `Answer Accuracy` |
| **G2** | **Bỏ sót ngoại lệ cấm & thiếu cơ chế xử lý câu hỏi thiếu dữ kiện** | **P01** chỉ dùng ngoại lệ ở mức chẩn đoán sau khi sinh; **P03 & P04** tập trung kiểm soát ảo giác tổng thể nhưng không mô hình hóa tường minh cạnh ngoại lệ (`EXCEPTION_OF`); **P04** thừa nhận hệ thống chưa được kiểm thử sâu cho câu hỏi mơ hồ/đa mục đích (*ambiguous queries*). | Không chủ động rà soát Điều 37 (mang thai, nuôi con <12 tháng, ốm đau...) dẫn đến phán "đúng luật" cho hành vi sa thải trái luật; hoặc tự đoán bừa loại HĐ khi người dùng nói chưa rõ. | **C3:** Cạnh `EXCEPTION_OF` trên Neo4j + **Condition–Evidence Matrix** (`SATISFIED` / `VIOLATED` / `MISSING_INFO`) + **Corrective Loop** + **Consistency Guard** bắt buộc từ chối phán bừa khi thiếu dữ kiện. | `Exception Coverage`, `Answer Accuracy` (đặc biệt trên nhóm `Q3_exception` & `is_underspecified`) |
| **G3** | **Thiếu truy xuất & suy luận theo hiệu lực văn bản theo thời gian (`event_date`)** | Cả **P01, P02 (ACL 2026), P03 (DS Journal 2026) và P04 (SJCS 2026)** đều vận hành trên snapshot văn bản/đồ thị tĩnh, chưa gắn khoảng thời gian hiệu lực `[effective_from, effective_to]` lên cả điều khoản và quan hệ sửa đổi/thay thế. | Năm 2026 có nhiều mốc chuyển giao hiệu lực lớn (Luật Việc làm 38/2013 hết hiệu lực 31/12/2025 → Luật 74/2025 hiệu lực 01/01/2026; NĐ 337/2025 HĐLĐ điện tử từ 01/01/2026; sửa đổi BLLĐ trong 18/VBHN-VPQH hiệu lực 01/01 & 01/07/2026). Đồ thị tĩnh dễ áp nhầm luật cũ/mới. | **C2:** Temporal Legal Knowledge Graph lưu song song mọi phiên bản kèm `[effective_from, effective_to]`, `AMENDS`, `REPLACES` + Hybrid Temporal Retrieval lọc theo `event_date`. | `Temporal Accuracy`, `Recall@K` (nhóm `Q5_temporal` & `Q6_compare`) |
| **G4** | **Thiếu benchmark Luật Lao động VN có chú thích cấu trúc điều kiện–ngoại lệ–thời gian & chi phí mô hình lớn** | Bộ 231 câu của **P01** thiên về cross-lingual EN–VI tổng quát; bộ 200 câu của **P04** không có nhãn checklist điều kiện/ngoại lệ và mốc thời gian chuyển giao 2025–2026; **P02** dùng `Qwen3-8B` + `GPT-4o-mini` dựng đồ thị cho luật hình sự Trung Quốc. | Không thể định lượng chính xác xem hệ thống *thực sự hiểu đủ điều kiện/ngoại lệ & đúng mốc thời gian* hay chỉ đoán trúng bề mặt; khó triển khai với mô hình nhẹ (`Qwen3-4B`). | **C4:** Bộ Benchmark Chấm dứt HĐLĐ VN (180–240 câu, 6 nhóm + câu thiếu dữ kiện, 2 góc nhìn NLĐ & NSDLĐ) với ground truth cấu trúc + đánh giá hiệu năng/độ trễ trên `Qwen3-4B`. | Thống kê dataset + Cohen's Kappa + tương quan Human Eval + Latency |

---

## 3. Ghi chú kiểm chứng (Gate 1 Checklist)
- [x] Đã xác minh thông tin chi tiết, DOI/link gốc, kết quả và hạn chế của 4 bài báo mỏ neo năm 2026 (`P01`, `P02`, `P03`, `P04`).
- [ ] Bổ sung thêm 10–15 công trình tiêu biểu nhất từ Trụ cột A–D (ở Chặng 2: `P1.2`–`P1.3`) vào Bảng 1.
- [ ] Đối chiếu lại trang số chính xác của `P01` khi tải PDF về máy (nếu cần trích nguyên văn câu trong báo cáo cuối kỳ).
