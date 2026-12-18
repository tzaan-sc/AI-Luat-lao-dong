# Báo cáo Làm sạch Lỗi OCR — Phase 7 (`P7.1`)

- **Phạm vi xử lý:** `145-2020-ND-CP` và `337-2025-ND-CP` (5 văn bản HTML/DOCX còn lại giữ nguyên 100%).
- **Số đơn vị được làm sạch:** `2265` đơn vị (`145-2020-ND-CP`: 661, `337-2025-ND-CP`: 184, `12-2022-ND-CP`: 881, `74-2024-ND-CP`: 15, `293-2025-ND-CP`: 19, `84-2015-QH13`: 236, `158-2025-ND-CP`: 269).
- **Tổng số lượt sửa lỗi dấu / ký tự rác OCR:** `8,757` lượt.
- **Kiểm định bảo toàn `unit_id`:** `100%` khớp nguyên vẹn (`3,976` đơn vị; 0 đơn vị thiếu ở `dev.jsonl`, `test.jsonl`, `legal_ontology_seed.yaml`).

## Top 20 mẫu lỗi OCR đã sửa

| Biểu thức lỗi OCR | Số lượt sửa |
|---|---:|
| `\bhợp đông\b` | 999 |
| `\bđôi với\b` | 654 |
| `\bbảo hiêm\b` | 634 |
| `\btô chức\b` | 537 |
| `\bđiêu (?=\d\|này\|kiện\|khoản\|chỉnh\|tra\|dưỡng)` | 500 |
| `\bđên (?=ngày\|mức\|hết\|khi\|nay\|thời điểm\|\d)` | 296 |
| `[ˆ„†©¡»«›`]+` | 284 |
| `\bgiây phép\b` | 215 |
| `\bhăng tháng\b` | 196 |
| `\bchê độ\b` | 195 |
| `\bnên tảng\b` | 157 |
| `\bthâm quyên\b` | 149 |
| `\bđiêm (?=[a-zđ]\b)` | 136 |
| `\bthơi giờ\b` | 132 |
| `\bmột sô\b` | 131 |
| `\bhô sơ\b` | 116 |
| `\by tê\b` | 111 |
| `\bgiải quyêt\b` | 108 |
| `\bđôi thoại\b` | 104 |
| `\bbồ sung\b` | 97 |

## Đối chiếu Trước / Sau trên các điều khoản trọng tâm

### `145-2020-ND-CP:v2021:Art07`
- **Trước:** Điều 7. Thời hạn báo trước khi đơn phương chấm dứt hợp đồng lao động đối với một số ngành, nghề, công việc đặc thù Ngành, nghề, công việc đặc thù và thời hạn báo trước khi đơn phương châm dứt hợp đông lao động quy định tại điêm d khoản 1 Điều 35 và điềm d khoả...
- **Sau:** Điều 7. Thời hạn báo trước khi đơn phương chấm dứt hợp đồng lao động đối với một số ngành, nghề, công việc đặc thù Ngành, nghề, công việc đặc thù và thời hạn báo trước khi đơn phương chấm dứt hợp đồng lao động quy định tại điểm d khoản 1 Điều 35 và điểm d khoả...

### `145-2020-ND-CP:v2021:Art08`
- **Trước:** Điều 8. Trợ cấp thôi việc, trợ cấp mất việc làm 1. Người sử dụng lao động có trách nhiệm chi trả trợ cấp thôi việc theo quy định tại Điều 46 của Bộ luật Lao động đối với người lao động đã làm Việc thường xuyên cho mình từ đủ 12 tháng trở lên khi hợp đồng lao đ...
- **Sau:** Điều 8. Trợ cấp thôi việc, trợ cấp mất việc làm 1. Người sử dụng lao động có trách nhiệm chi trả trợ cấp thôi việc theo quy định tại Điều 46 của Bộ luật Lao động đối với người lao động đã làm việc thường xuyên cho mình từ đủ 12 tháng trở lên khi hợp đồng lao đ...

### `145-2020-ND-CP:v2021:Art59`
- **Trước:** Điều 59. Sự đồng ý của người lao động khi làm thêm giờ 1. Trừ các trường hợp quy định tại Điều 108 của Bộ luật Lao động, các trường hợp khác khi tô chức làm thêm giờ, người sử dụng lao động phải được sự đông ý của người lao động tham gia làm thêm về các nội du...
- **Sau:** Điều 59. Sự đồng ý của người lao động khi làm thêm giờ 1. Trừ các trường hợp quy định tại Điều 108 của Bộ luật Lao động, các trường hợp khác khi tổ chức làm thêm giờ, người sử dụng lao động phải được sự đồng ý của người lao động tham gia làm thêm về các nội du...

### `145-2020-ND-CP:v2021:Art60`
- **Trước:** Điều 60. Giới hạn số giờ làm thêm Í. Tổng số giờ làm thêm không quá 50% số giờ làm việc bình thường trong 01 ngày khi làm thêm vào ngày làm việc bình thường, trừ trường hợp quy định tại khoản 2, khoản 3 Điều này. 2. Trường hợp áp dụng quy định thời giờ làm việ...
- **Sau:** Điều 60. Giới hạn số giờ làm thêm 1. Tổng số giờ làm thêm không quá 50% số giờ làm việc bình thường trong 01 ngày khi làm thêm vào ngày làm việc bình thường, trừ trường hợp quy định tại khoản 2, khoản 3 Điều này. 2. Trường hợp áp dụng quy định thời giờ làm việ...

### `145-2020-ND-CP:v2021:Art70`
- **Trước:** Điều 70. Trình tự, thủ tục xử lý kỷ luật lao động Trình tự, thủ tục xử lý kỷ luật lao động tại khoản 6 Điều 122 của Bộ luật Lao động được quy định như sau: 1. Khi phát hiện người lao động có hành vi vi phạm kỷ luật lao động tại thời điểm xảy ra hành vi vi phạm...
- **Sau:** Điều 70. Trình tự, thủ tục xử lý kỷ luật lao động Trình tự, thủ tục xử lý kỷ luật lao động tại khoản 6 Điều 122 của Bộ luật Lao động được quy định như sau: 1. Khi phát hiện người lao động có hành vi vi phạm kỷ luật lao động tại thời điểm xảy ra hành vi vi phạm...

### `337-2025-ND-CP:v2026:Art09`
- **Trước:** Điều 9. Sửa đồi, bổ sung, tạm hoãn, chấm dứt hợp đồng lao động điện tử 1. Trường hợp hợp đồng lao động đã được giao kết thông qua phương tiện điện tử thì việc sửa đôi, bô sung, tạm hoãn, châm dứt hợp đông lao động điện tử được thực hiện như đôi với việc giao k...
- **Sau:** Điều 9. Sửa đổi, bổ sung, tạm hoãn, chấm dứt hợp đồng lao động điện tử 1. Trường hợp hợp đồng lao động đã được giao kết thông qua phương tiện điện tử thì việc sửa đổi, bổ sung, tạm hoãn, chấm dứt hợp đồng lao động điện tử được thực hiện như đối với việc giao k...
