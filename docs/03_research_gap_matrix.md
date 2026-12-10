# 03. So sánh Công trình Liên quan & Ma trận Khoảng trống (Research Gap Matrix)

> **Quy tắc khoa học:** Chỉ đánh dấu `✅` khi bài báo gốc thực sự thiết kế cơ chế và có thực nghiệm đo lường rõ ràng; đánh dấu `⚠️` nếu chỉ đề cập một phần/gián tiếp; đánh dấu `❌` nếu không giải quyết. Mọi ô cần đối chiếu lại sau khi đọc toàn văn ở Phase 1.

---

## 1. Bảng so sánh Related Work (Related Work Comparison Matrix)

| Công trình | Năm / Venue | Luật VN | Multi-article / Graph | Hiệu lực theo thời gian (`t`) | Phân rã Điều kiện (C1) | Phát hiện Ngoại lệ (C3) | Kiểm chứng Trích dẫn | Kiểm chứng Độ bao phủ Điều kiện | Xử lý Thiếu dữ kiện |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Pham & Phan (KG+RAG VN)** | 2026 / DS Journal | ✅ | ✅ | ❌ *(cần xác minh)* | ❌ *(cần xác minh)* | ❌ *(cần xác minh)* | ✅ | ❌ | ❌ |
| **LegalGraphRAG (Chen et al.)** | 2026 / ACL | ❌ | ✅ | ❌ *(cần xác minh)* | ⚠️ *(cần xác minh)* | ⚠️ *(cần xác minh)* | ✅ | ⚠️ | ❌ |
| **Cross-Lingual VN Labour QA (Nguyen et al.)** | 2026 / NLLP | ✅ | ⚠️ | ❌ *(cần xác minh)* | ❌ *(cần xác minh)* | ⚠️ *(cần xác minh)* | ✅ | ❌ *(ghi nhận yếu)* | ❌ |
| *(Thêm bài báo #4...)* | | | | | | | | | |
| *(Thêm bài báo #5...)* | | | | | | | | | |
| **CT-LegalRAG (Đề xuất)** | **2026–2027** | **✅** | **✅** | **✅** | **✅** | **✅** | **✅** | **✅** | **✅** |

---

## 2. Ma trận Khoảng trống Nghiên cứu (Research Gap Matrix)

| Mã Gap | Vấn đề tồn tại | Bằng chứng từ công trình trước *(ghi trích dẫn cụ thể)* | Hệ quả trong bài toán Chấm dứt HĐLĐ VN | Giải pháp đề xuất trong CT-LegalRAG | Chỉ số chứng minh |
|---|---|---|---|---|---|
| **G1** | **Thiếu độ bao phủ điều kiện pháp lý bắt buộc** | NLLP 2026 (Nguyen et al.) ghi nhận đánh giá con người vẫn thấy thiếu sót ở tính đầy đủ quy trình & điều kiện bắt buộc dù đã có Verifier. *(Bổ sung thêm 3–5 trích dẫn ở P1.3)* | Trả lời đúng Điều 36 nhưng quên kiểm tra thời hạn báo trước hoặc điều kiện hình thức → kết luận sai pháp luật. | **C1:** Phân rã tình huống thành danh sách điều kiện bắt buộc (Graph-guided Decomposition) + truy xuất riêng cho từng điều kiện. | `Condition Coverage`, `Answer Accuracy` |
| **G2** | **Bỏ sót ngoại lệ & nhóm bảo vệ đặc biệt** | Các hệ RAG/GraphRAG hiện tại thiên về khớp tương đồng ngữ nghĩa với điều khoản chính, ít kiểm tra chủ động điều khoản cấm/ngoại lệ. *(Bổ sung trích dẫn)* | Không tự động rà soát Điều 37 (mang thai, nuôi con <12 tháng, ốm đau...) dẫn đến tư vấn cho phép sa thải trái luật. | **C3:** Quan hệ `EXCEPTION_OF` trên đồ thị + Condition & Exception Verifier bắt buộc kiểm tra các ngoại lệ liên quan + Consistency Guard. | `Exception Coverage`, `Answer Accuracy` |
| **G3** | **Thiếu truy xuất & suy luận theo mốc hiệu lực thời gian** | Các hệ GraphRAG cho luật VN (DS Journal 2026) và đa tác tử (ACL 2026) chủ yếu vận hành trên snapshot luật tĩnh. *(Bổ sung trích dẫn Temporal RAG)* | Nhầm lẫn giữa Luật Việc làm 38/2013 vs 74/2025, thiếu NĐ 337/2025 về HĐLĐ điện tử, hoặc nhầm mốc hiệu lực các điều sửa đổi BLLĐ năm 2026. | **C2:** Temporal Legal Graph với `[effective_from, effective_to]` trên cả Node & Edge + Hybrid Temporal Retrieval tại `event_date`. | `Temporal Accuracy`, `Recall@K` |
| **G4** | **Thiếu benchmark có chú thích điều kiện–ngoại lệ–thời gian cho luật lao động VN** | Bộ 231 câu NLLP 2026 tập trung cross-lingual & QA tổng quát; chưa có benchmark chuyên sâu cho chấm dứt HĐLĐ kèm mốc hiệu lực 2026 và checklist điều kiện/ngoại lệ chuẩn hóa. | Không thể đo đạc định lượng xem hệ thống có thực sự kiểm tra đủ điều kiện/ngoại lệ hay chỉ "đoán trúng kết luận". | **C4:** Bộ Benchmark Chấm dứt HĐLĐ (180–240 câu, 6 nhóm + câu thiếu dữ kiện) với ground truth cấu trúc (`required_conditions`, `exceptions`, `event_date`). | Thống kê dataset + Cohen's Kappa + độ tương quan Human Eval |

---

## 3. Ghi chú kiểm chứng (Gate 1 Checklist)
- [ ] Đã kiểm tra lại từng dấu `*(cần xác minh)*` bằng bản PDF toàn văn của 3 bài 2026.
- [ ] Đã bổ sung ít nhất 10–15 công trình tiêu biểu nhất từ `papers_tracker.csv` vào Bảng 1.
- [ ] Mọi tuyên bố khoảng trống đều có trích dẫn học thuật cụ thể kèm năm và hội nghị/tạp chí.
