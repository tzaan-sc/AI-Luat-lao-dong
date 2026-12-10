# 01. Phạm vi Nghiên cứu (Research Scope)

> **Trạng thái:** Bản nháp khởi tạo (cập nhật và đóng băng sau khi hoàn tất Gate 1)  
> **Mốc pháp lý tham chiếu:** Tháng 12/2026

---

## 1. Tên đề tài & Hướng nghiên cứu

- **Tên tiếng Việt:** Nghiên cứu và phát triển hệ thống hỏi đáp pháp luật lao động Việt Nam dựa trên **CT-LegalRAG** (Truy xuất và suy luận pháp luật có nhận thức điều kiện, ngoại lệ và hiệu lực văn bản theo thời gian).
- **Tên tiếng Anh:** *CT-LegalRAG: Condition-aware Temporal Legal Retrieval-Augmented Generation for Vietnamese Labor Law*.
- **Lĩnh vực:** LegalTech AI / Natural Legal Language Processing (NLLP) / Information Retrieval & Reasoning.

---

## 2. Đối tượng sử dụng & Góc nhìn phân tích (Đã chốt: Option C)

Hệ thống phục vụ **cả hai chủ thể của quan hệ lao động** nhưng giới hạn sâu trong bài toán **Chấm dứt hợp đồng lao động**:

| Đối tượng | Nhu cầu điển hình cần hệ thống phân tích |
|---|---|
| **Người lao động (NLĐ)** | Quyền đơn phương chấm dứt HĐLĐ; trường hợp không cần báo trước; kiểm tra việc công ty sa thải/chấm dứt HĐLĐ có đúng luật không; quyền bảo vệ đặc biệt (thai sản, nuôi con nhỏ, ốm đau...); trợ cấp thôi việc / mất việc làm / bảo hiểm thất nghiệp; quyền lợi khi bị chấm dứt trái luật. |
| **Người sử dụng lao động (NSDLĐ)** | Căn cứ hợp pháp để đơn phương chấm dứt HĐLĐ hoặc cho thôi việc do thay đổi cơ cấu; thời hạn báo trước chuẩn theo loại HĐ và ngành nghề đặc thù; các trường hợp bị cấm đơn phương chấm dứt; nghĩa vụ thanh toán và thủ tục chốt sổ/trả giấy tờ khi chấm dứt. |

---

## 3. Ranh giới Phạm vi Thực nghiệm (In-Scope vs Out-of-Scope)

### 3.1. Trong phạm vi (IN-SCOPE)
Tập trung sâu vào **Chấm dứt hợp đồng lao động** (cốt lõi là Chương III — Mục 3 Bộ luật Lao động và các quy định dẫn chiếu liên quan):
1. Các trường hợp chấm dứt HĐLĐ (Điều 34 BLLĐ).
2. Quyền đơn phương chấm dứt HĐLĐ của NLĐ & trường hợp miễn báo trước (Điều 35 BLLĐ).
3. Quyền đơn phương chấm dứt HĐLĐ của NSDLĐ & thời hạn báo trước (Điều 36 BLLĐ + NĐ 145/2020 về ngành nghề đặc thù).
4. Các trường hợp NSDLĐ **không được** thực hiện quyền đơn phương chấm dứt HĐLĐ (Điều 37 BLLĐ — nhóm ngoại lệ trọng tâm) và các bảo vệ đặc biệt liên quan (thai sản, nuôi con dưới 12 tháng tuổi, cán bộ công đoàn...).
5. Hủy bỏ việc đơn phương chấm dứt HĐLĐ (Điều 38) và chấm dứt HĐLĐ trái pháp luật & nghĩa vụ bồi thường của hai bên (Điều 39, 40, 41).
6. Nghĩa vụ của NSDLĐ khi thay đổi cơ cấu, công nghệ, lý do kinh tế hoặc chia, tách, hợp nhất, sáp nhập (Điều 42, 43, 44).
7. Thông báo chấm dứt, trợ cấp thôi việc, trợ cấp mất việc làm, trách nhiệm khi chấm dứt HĐLĐ (Điều 45, 46, 47, 48 + hướng dẫn tại NĐ 145/2020/NĐ-CP).
8. Giao kết, sửa đổi và chấm dứt **hợp đồng lao động điện tử** theo Nghị định 337/2025/NĐ-CP (hiệu lực 01/01/2026).
9. Điều kiện hưởng **trợ cấp thất nghiệp** sau khi chấm dứt HĐLĐ (so sánh chuyển tiếp Luật Việc làm 38/2013/QH13 vs Luật Việc làm 74/2025/QH15 hiệu lực 01/01/2026).
10. Các điều khoản sửa đổi, bổ sung BLLĐ có hiệu lực trong giai đoạn 2025–2026 (theo VBHN 18/VBHN-VPQH ngày 12/02/2026).

### 3.2. Ngoài phạm vi giai đoạn hiện tại (OUT-OF-SCOPE)
- Giải quyết tranh chấp lao động tập thể, hòa giải, trọng tài, thủ tục tố tụng tại Tòa án.
- An toàn vệ sinh lao động chuyên sâu, quản lý lao động nước ngoài chi tiết (trừ điều khoản chấm dứt HĐLĐ theo Điều 34).
- Quyết toán thuế thu nhập cá nhân và tính toán chi tiết chế độ hưu trí/tử tuất theo toàn bộ Luật BHXH.
- Tư vấn soạn thảo hợp đồng thương mại hoặc pháp luật dân sự ngoài quan hệ lao động.

---

## 4. Cơ sở dữ liệu pháp luật cốt lõi (Corpus Scope — Cập nhật 12/2026)

| STT | Văn bản | Số hiệu | Mốc hiệu lực chính | Vai trò trong nghiên cứu |
|---:|---|---|---|---|
| 1 | Bộ luật Lao động (gốc) | `45/2019/QH14` | Từ `01/01/2021` | Nguồn luật lõi giai đoạn 2021–2025 |
| 2 | Văn bản hợp nhất Bộ luật Lao động | `18/VBHN-VPQH` | Ban hành `12/02/2026` | Hợp nhất BLLĐ cùng các nội dung sửa đổi từ Luật 71/2025/QH15, 113/2025/QH15 (hiệu lực `01/07/2026`), 124/2025/QH15 (hiệu lực `01/01/2026`) |
| 3 | Nghị định hướng dẫn thi hành BLLĐ | `145/2020/NĐ-CP` | Từ `01/02/2021` *(cần rà soát nghị định sửa đổi nếu có)* | Quy định chi tiết về thời hạn báo trước ngành đặc thù, cách tính trợ cấp thôi việc/mất việc |
| 4 | Luật Việc làm (cũ) | `38/2013/QH13` | `01/01/2015` – `31/12/2025` | Dùng cho câu hỏi Temporal mốc trước `01/01/2026` về bảo hiểm thất nghiệp |
| 5 | Luật Việc làm (mới) | `74/2025/QH15` | Từ `01/01/2026` | Thay thế Luật 38/2013/QH13 — tạo cặp chuyển đổi hiệu lực cực kỳ rõ cho đánh giá Temporal |
| 6 | Nghị định về HĐLĐ điện tử | `337/2025/NĐ-CP` | Từ `01/01/2026` | Quy định mới về hợp đồng lao động điện tử từ năm 2026 |
| 7 | *(Tùy chọn)* Bộ luật Lao động (cũ) | `10/2012/QH13` | `01/05/2013` – `31/12/2020` | Mở rộng tập test chuyển tiếp trước/sau `01/01/2021` |

> **Nguồn thu thập chính thức duy nhất:** [Cơ sở dữ liệu quốc gia về văn bản pháp luật (vbpl.moj.gov.vn)](https://vbpl.moj.gov.vn/) và [Công báo Chính phủ (congbao.chinhphu.vn)](https://congbao.chinhphu.vn/).

---

## 5. Câu hỏi kiểm tra phạm vi (Hoàn thành ở Phase 1)
- [ ] Đã rà soát toàn bộ danh mục nghị định/thông tư sửa đổi NĐ `145/2020/NĐ-CP` (nếu có đến tháng 12/2026) chưa?
- [ ] Đã liệt kê chính xác danh sách các Điều cụ thể trong BLLĐ bị sửa đổi bởi Luật `71/2025`, `113/2025`, `124/2025` để thiết kế câu hỏi Temporal chưa?
