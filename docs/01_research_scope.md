# 01. Phạm vi Nghiên cứu (Research Scope)

> **Trạng thái:** Đã chốt tại Gate 1 (sau khi hoàn tất Literature Review 37 bài và rà soát mốc hiệu lực pháp luật đến 12/2026)  
> **Mốc pháp lý tham chiếu mặc định (`default_reference_date`):** `2026-12-10`

---

## 1. Tên đề tài & Hướng nghiên cứu

- **Tên tiếng Việt:** Nghiên cứu và phát triển hệ thống hỏi đáp pháp luật lao động Việt Nam dựa trên **CT-LegalRAG** (Truy xuất và suy luận pháp luật có nhận thức điều kiện, ngoại lệ và hiệu lực văn bản theo thời gian).
- **Tên tiếng Anh:** *CT-LegalRAG: Condition-aware Temporal Legal Retrieval-Augmented Generation for Vietnamese Labor Law*.
- **Lĩnh vực:** LegalTech AI / Natural Legal Language Processing (NLLP) / Information Retrieval & Reasoning.

---

## 2. Đối tượng sử dụng & Góc nhìn phân tích (Đã chốt: Option C)

Hệ thống phục vụ **cả hai chủ thể của quan hệ lao động** nhưng giới hạn chiều sâu thực nghiệm ở bài toán **Chấm dứt hợp đồng lao động**:

| Đối tượng | Nhu cầu điển hình cần hệ thống phân tích |
|---|---|
| **Người lao động (NLĐ)** | Quyền đơn phương chấm dứt HĐLĐ; trường hợp miễn báo trước; kiểm tra tính hợp pháp khi công ty sa thải/đơn phương chấm dứt; bảo vệ đặc biệt (mang thai, nghỉ thai sản, nuôi con <12 tháng tuổi, ốm đau...); trợ cấp thôi việc, trợ cấp mất việc làm, điều kiện & thời điểm hưởng trợ cấp thất nghiệp; quyền lợi khi bị chấm dứt trái luật. |
| **Người sử dụng lao động (NSDLĐ)** | Căn cứ hợp pháp để đơn phương chấm dứt HĐLĐ hoặc cho thôi việc do thay đổi cơ cấu/công nghệ/lý do kinh tế; thời hạn báo trước theo loại HĐ và ngành nghề đặc thù; các trường hợp bị cấm đơn phương chấm dứt; thủ tục chấm dứt HĐLĐ điện tử; nghĩa vụ thanh toán và trả sổ/giấy tờ khi chấm dứt. |

---

## 3. Ranh giới Phạm vi Thực nghiệm (In-Scope vs Out-of-Scope)

### 3.1. Trong phạm vi (IN-SCOPE)
1. **Lõi Bộ luật Lao động (Chương III — Mục 3 & các điều bảo vệ đặc biệt liên quan):**
   - Các trường hợp chấm dứt HĐLĐ (**Điều 34**).
   - Quyền đơn phương chấm dứt HĐLĐ của NLĐ & miễn báo trước (**Điều 35**).
   - Quyền đơn phương chấm dứt HĐLĐ của NSDLĐ & thời hạn báo trước (**Điều 36** + **Điều 7 NĐ 145/2020** về ngành, nghề, công việc đặc thù).
   - Các trường hợp NSDLĐ **không được** đơn phương chấm dứt HĐLĐ (**Điều 37** — ngoại lệ cấm trọng tâm) kết hợp quy định bảo vệ thai sản & nuôi con nhỏ (**Điều 137, Điều 139** đã sửa đổi năm 2025–2026).
   - Hủy bỏ đơn phương chấm dứt (**Điều 38**) và hậu quả pháp lý của đơn phương chấm dứt trái pháp luật (**Điều 39, 40, 41**).
   - Nghĩa vụ khi thay đổi cơ cấu, công nghệ, lý do kinh tế, chia/tách/hợp nhất/sáp nhập (**Điều 42, 43, 44**).
   - Thông báo chấm dứt, trợ cấp thôi việc, trợ cấp mất việc làm, trách nhiệm khi chấm dứt (**Điều 45, 46, 47, 48** + **Điều 8 NĐ 145/2020** về thời gian tính trợ cấp gồm cả thử việc và các trường hợp loại trừ).
2. **Chấm dứt & sửa đổi Hợp đồng lao động điện tử:** **Nghị định 337/2025/NĐ-CP** (đặc biệt **Điều 9** về sửa đổi, tạm hoãn, chấm dứt HĐLĐ điện tử bằng thông điệp dữ liệu ký số, hiệu lực `01/01/2026`).
3. **Chế độ Trợ cấp thất nghiệp sau khi chấm dứt HĐLĐ (Chuyển tiếp thời gian 2025 → 2026):** So sánh **Luật Việc làm 38/2013/QH13** (hiệu lực đến `31/12/2025`) vs **Luật Việc làm 74/2025/QH15** (hiệu lực từ `01/01/2026`, đặc biệt **Điều 38 & Điều 39**).
4. **Sửa đổi BLLĐ hợp nhất tại `18/VBHN-VPQH` (12/02/2026):** Đặc biệt sửa đổi **Điều 139** theo Luật Dân số `113/2025/QH15` (hiệu lực `01/07/2026`), cùng các điều sửa đổi từ Luật `71/2025/QH15` và `124/2025/QH15` (hiệu lực `01/01/2026`).

### 3.2. Ngoài phạm vi giai đoạn hiện tại (OUT-OF-SCOPE)
- Giải quyết tranh chấp lao động tập thể, đình công, hòa giải, trọng tài, thủ tục tố tụng tại Tòa án.
- An toàn vệ sinh lao động chuyên sâu, quy trình cấp giấy phép lao động cho người nước ngoài (chỉ giữ trường hợp chấm dứt HĐLĐ tại Điều 34).
- Quyết toán thuế TNCN và tính toán chi tiết chế độ hưu trí/tử tuất theo toàn bộ Luật BHXH.
- Hợp đồng dịch vụ dân sự/thương mại không phải quan hệ lao động.

---

## 4. Bốn Mốc Chuyển giao Hiệu lực Trọng tâm (Đã xác minh cho Bài toán Temporal)

Đây là **4 điểm bẻ gãy thời gian có thật** mà hệ RAG/GraphRAG tĩnh chắc chắn sẽ trả lời sai nếu không xét `event_date` — dùng trực tiếp để thiết kế nhóm câu hỏi `Q5_temporal` và `Q6_compare` ở Phase 2:

| Mốc hiệu lực | Văn bản thay đổi | Quy định TRƯỚC mốc | Quy định TỪ mốc trở đi | Tác động tới Chấm dứt HĐLĐ |
|---|---|---|---|---|
| **`01/01/2026`** | **Luật Việc làm `74/2025/QH15`** thay thế `38/2013/QH13` | - Loại trừ BHTN: chỉ khi *"đã hưởng lương hưu"*.<br>- Chờ xét duyệt: **15 ngày làm việc** (hưởng từ ngày làm việc thứ **16**). | - **Điểm a Khoản 1 Điều 38:** Loại trừ ngay khi **"đủ điều kiện hưởng lương hưu"**.<br>- **Khoản 3 Điều 39:** Giảm chờ còn **10 ngày làm việc** (hưởng từ ngày làm việc thứ **11**). | Thay đổi trực tiếp kết luận điều kiện & thời điểm hưởng trợ cấp thất nghiệp sau khi nghỉ việc. |
| **`01/01/2026`** | **Nghị định `337/2025/NĐ-CP`** (HĐLĐ điện tử) | Chưa có nghị định chuyên biệt quy định nền tảng & thủ tục chấm dứt HĐLĐ điện tử. | **Điều 9 NĐ 337/2025:** Cho phép sửa đổi, tạm hoãn và **chấm dứt HĐLĐ điện tử** bằng thông điệp dữ liệu ký số có giá trị như văn bản giấy. | Quy định thủ tục & tính hợp pháp của thông báo/thỏa thuận chấm dứt HĐLĐ điện tử từ năm 2026. |
| **`01/07/2026`** | **Luật Dân số `113/2025/QH15`** sửa **Điều 139 BLLĐ** *(hợp nhất tại `18/VBHN-VPQH`)* | Lao động nữ sinh con thứ hai nghỉ thai sản **06 tháng**. | Lao động nữ sinh con thứ hai được nghỉ thai sản **07 tháng**. | Mở rộng khoảng thời gian "đang nghỉ thai sản" được bảo vệ chống đơn phương chấm dứt HĐLĐ theo Điều 37 & Điều 137 BLLĐ. |
| **`01/01/2021`** *(Mở rộng)* | **BLLĐ `45/2019/QH14`** thay thế `10/2012/QH13` | NLĐ làm HĐ xác định thời hạn muốn đơn phương chấm dứt **phải có lý do luật định** (Điều 37 BLLĐ 2012). | **Điều 35 BLLĐ 2019:** NLĐ được đơn phương chấm dứt **không cần lý do**, chỉ cần báo trước đúng hạn. | Tạo bài kiểm tra tương phản rất rõ cho các tình huống tranh chấp lịch sử trước/sau 2021. |

---

## 5. Cơ sở dữ liệu pháp luật cốt lõi (Corpus Scope — Cập nhật 12/2026)

| STT | Văn bản | Số hiệu | Mốc hiệu lực | Vai trò trong hệ thống |
|---:|---|---|---|---|
| 1 | Bộ luật Lao động (bản gốc) | `45/2019/QH14` | Từ `01/01/2021` | Luật lõi giai đoạn 2021–2025 (các điều không sửa vẫn tiếp tục hiệu lực) |
| 2 | Văn bản hợp nhất BLLĐ năm 2026 | `18/VBHN-VPQH` | Ban hành `12/02/2026` | Hợp nhất sửa đổi từ Luật `71/2025/QH15` (`01/01/2026`), `124/2025/QH15` (`01/01/2026`), `113/2025/QH15` (`01/07/2026` — Điều 139) |
| 3 | Nghị định hướng dẫn thi hành BLLĐ | `145/2020/NĐ-CP` | Từ `01/02/2021` | Hướng dẫn thời hạn báo trước ngành đặc thù (Điều 7) & trợ cấp thôi việc/mất việc (Điều 8 — giữ nguyên nguyên tắc cốt lõi đến 12/2026) |
| 4 | Luật Việc làm (cũ) | `38/2013/QH13` | `01/01/2015` – `31/12/2025` | Phiên bản trước mốc `01/01/2026` về bảo hiểm thất nghiệp |
| 5 | Luật Việc làm (mới) | `74/2025/QH15` | Từ `01/01/2026` | Thay thế Luật `38/2013/QH13` — điểm mới tại Điều 38, Điều 39 |
| 6 | Nghị định về HĐLĐ điện tử | `337/2025/NĐ-CP` | Từ `01/01/2026` | Thủ tục giao kết, sửa đổi, chấm dứt HĐLĐ điện tử (Điều 9) |
| 7 | *(Tùy chọn)* Bộ luật Lao động (cũ) | `10/2012/QH13` | `01/05/2013` – `31/12/2020` | Chỉ lấy Chương III — Mục 3 (Chấm dứt HĐLĐ) để mở rộng test Temporal trước 2021 |

> **Nguồn thu thập chính thức duy nhất:** [vbpl.moj.gov.vn](https://vbpl.moj.gov.vn/) và [congbao.chinhphu.vn](https://congbao.chinhphu.vn/).

---

## 6. Checklist kiểm tra phạm vi (Gate 1 — Đã hoàn tất)
- [x] Đã rà soát tình trạng hiệu lực Nghị định `145/2020/NĐ-CP` (Điều 7, Điều 8 vẫn giữ vai trò hướng dẫn cốt lõi đến 12/2026).
- [x] Đã xác minh chính xác các mốc sửa đổi/thay thế năm 2025–2026 (`18/VBHN-VPQH` / Điều 139 theo Luật `113/2025`, Luật Việc làm `74/2025` Điều 38–39, NĐ `337/2025` Điều 9).
