# HƯỚNG DẪN BIÊN SOẠN & GẮN NHÃN BỘ BENCHMARK CHẤM DỨT HĐLĐ VIỆT NAM (P2.5)

> **Mã bộ dữ liệu:** `VN-LaborTermination-CTBench-2026`  
> **Quy mô:** `200` câu hỏi kiểm thử có cấu trúc (`dev.jsonl`: **50 câu [25%]**, `test.jsonl`: **150 câu [75%]**, chia phân tầng cố định với `RANDOM_SEED = 42`)  
> **Lược đồ kiểm định:** [benchmark_item_schema.json](file:///d:/AI/AI-Phapluat/AI-Luat-lao-dong/data/schemas/benchmark_item_schema.json)  
> **Corpus đối chiếu:** [legal_units.jsonl](file:///d:/AI/AI-Phapluat/AI-Luat-lao-dong/data/processed/legal_units.jsonl) (3,956 đơn vị điều khoản từ 7 văn bản chính thống)

---

## 1. Mục tiêu khoa học & Phân bổ 6 nhóm câu hỏi

Bộ Benchmark được thiết kế để đánh giá định lượng toàn diện 3 năng lực cốt lõi của **CT-LegalRAG** so với các mô hình cơ sở (`M1 Naive RAG`, `M2 Hybrid RAG`, `M3 GraphRAG`, `M4 Temporal RAG`):
1. **Condition-aware Reasoning (C1):** Phân rã tình huống thành đầy đủ các điều kiện pháp lý bắt buộc (lý do, loại hợp đồng, thời hạn báo trước, thủ tục, quyền lợi), bao gồm phát hiện dữ kiện bị thiếu (`is_underspecified = true`).
2. **Temporal Legal Retrieval (C2):** Lọc chính xác văn bản và phiên bản điều khoản có hiệu lực tại `event_date` (và so sánh 2 mốc `[event_date, comparison_date]`).
3. **Exception & Evidence Verification (C3):** Phát hiện ngoại lệ cấm chấm dứt, miễn báo trước, ngành nghề đặc thù và loại trừ trợ cấp.

| Nhóm (`category`) | Tổng số | `dev` (25%) | `test` (75%) | Trọng tâm kiểm thử |
|---|---:|---:|---:|---|
| `Q1_lookup` | **24** | 6 | 18 | Tra cứu trực tiếp quy định rõ ràng từ 1–2 điều khoản |
| `Q2_condition` | **40** | 10 | 30 | Tình huống đòi hỏi kiểm đủ 2–4 điều kiện bắt buộc (cân bằng `LEGAL` & `ILLEGAL`) |
| `Q3_exception` | **40** | 10 | 30 | Tình huống có ngoại lệ ẩn: cấm chấm dứt (Điều 37, 137.3, 177.3, 122.4), miễn báo trước (Điều 35.2, 36.3), báo trước đặc thù 120 ngày (NĐ 145 Điều 7), loại trừ trợ cấp (NĐ 145 Điều 8.1, Luật 74/2025 Điều 38.1.a) |
| `Q4_multihop` | **44** | 11 | 33 | Suy luận liên điều khoản / liên văn bản (**gồm 18 câu cố ý thiếu dữ kiện `is_underspecified = true`**) |
| `Q5_temporal` | **30** | 7 | 23 | Phân bổ đều 4 mốc chuyển giao: `01/01/2026` BHTN (8), `01/01/2026` HĐLĐ điện tử (7), `01/07/2026` Điều 139 thai sản (8), `01/01/2021` BLLĐ 2012 vs 2019 (7) |
| `Q6_compare` | **22** | 6 | 16 | So sánh trực tiếp quy định giữa `event_date` và `comparison_date` trên cả 4 mốc chuyển giao |
| **Tổng cộng** | **200** | **50** | **150** | Cân bằng góc nhìn `employee` (~45%), `employer` (~40%) và `both` (~15%) |

---

## 2. Quy tắc gán nhãn kết luận (`gold_verdict`)

| Nhãn `gold_verdict` | Khi nào áp dụng |
|---|---|
| `LEGAL` | Tình huống đủ dữ kiện để kết luận hành vi/quyết định tuân thủ đầy đủ mọi điều kiện bắt buộc và không vi phạm ngoại lệ cấm nào (hoặc được hưởng miễn trừ hợp lệ như miễn báo trước). |
| `ILLEGAL` | Tình huống vi phạm ít nhất một điều kiện bắt buộc (`VIOLATED`) hoặc chạm vào ngoại lệ cấm (`TRIGGERED_VIOLATED`), bất kể các điều kiện khác có thỏa mãn hay không. |
| `CONDITIONAL_NEED_INFO` | Dùng khi `is_underspecified = true`: thiếu ít nhất 1 dữ kiện pháp lý quyết định (`MISSING_INFO`) khiến không thể kết luận chắc chắn hợp pháp hay trái pháp luật (VD: thiếu loại hợp đồng, thiếu ngày báo trước, chưa rõ có thuộc diện bảo vệ Điều 37 hay không, chưa rõ quy chế đánh giá hoàn thành công việc). |
| `FACTUAL_EXPLANATION` | Câu hỏi tra cứu quy định, mức trợ cấp, trình tự thủ tục, xác định văn bản áp dụng theo thời gian hoặc so sánh 2 mốc pháp luật (không phải câu hỏi đúng/sai cho 1 hành vi cụ thể). |

---

## 3. Quy tắc gán nhãn Điều kiện (`required_conditions`) & Ngoại lệ (`applicable_exceptions`)

### 3.1. Trạng thái của `required_conditions[].expected_status`
- `SATISFIED`: Tình huống nêu rõ dữ kiện đáp ứng điều kiện luật định.
- `VIOLATED`: Tình huống nêu rõ dữ kiện vi phạm điều kiện luật định (VD: báo trước 15 ngày cho HĐ không xác định thời hạn thay vì 45 ngày; họp kỷ luật không báo trước 5 ngày làm việc).
- `MISSING_INFO`: Tình huống không cung cấp thông tin để xác minh điều kiện bắt buộc này (bắt buộc có ít nhất 1 mục `MISSING_INFO` khi `is_underspecified = true`).
- `NOT_APPLICABLE`: Dùng cho câu hỏi tra cứu/so sánh (`FACTUAL_EXPLANATION`) khi liệt kê các điều kiện pháp lý bắt buộc mà hệ thống phải nêu đầy đủ trong câu trả lời.

### 3.2. Trạng thái của `applicable_exceptions[].expected_status`
- `TRIGGERED_VIOLATED`: Ngoại lệ bảo vệ/cấm bị kích hoạt và bị vi phạm (VD: chấm dứt HĐ với lao động nữ đang mang thai hoặc nuôi con dưới 12 tháng tuổi; sa thải khi NLĐ đang nghỉ ốm đau điều trị).
- `TRIGGERED_WAIVED`: Ngoại lệ miễn trừ/thay đổi quy tắc được kích hoạt hợp lệ (VD: NLĐ bị chậm lương được quyền nghỉ ngay không cần báo trước theo Điều 35.2.b; NSDLĐ miễn báo trước khi NLĐ tự ý bỏ việc 5 ngày làm việc liên tục theo Điều 36.3; ngành hàng không áp dụng quy tắc đặc thù 120 ngày theo Điều 7 NĐ 145/2020).
- `MISSING_INFO`: Chưa rõ tình huống có rơi vào ngoại lệ cấm/miễn trừ hay không (VD: câu hỏi thiếu thông tin về tình trạng thai sản/ốm đau/cán bộ công đoàn).
- `NOT_APPLICABLE`: Ngoại lệ cần được đề cập trong phần giải thích/so sánh (VD: nêu rõ trường hợp ngoại lệ trong câu hỏi `Q1_lookup` hoặc `Q6_compare`).

### 3.3. Quy ước đặt mã chuẩn hóa
Tất cả `condition_id` và `exception_id` ưu tiên sử dụng bộ mã chuẩn từ [legal_ontology_seed.yaml](file:///d:/AI/AI-Phapluat/AI-Luat-lao-dong/data/processed/legal_ontology_seed.yaml) (nhóm `C_*` và `E_*`) để ánh xạ nhất quán giữa Knowledge Graph và bộ đo **Condition Coverage / Exception Coverage**.

---

## 4. Quy tắc kiểm soát chất lượng & chống rò rỉ dữ liệu

1. **Ngôn ngữ tự nhiên, chống lộ đáp án (Anti-Shortcut):** Câu hỏi được viết theo văn phong người lao động, nhân sự (HR), quản lý doanh nghiệp thực tế; **hạn chế tối đa** việc ghi thẳng số hiệu Điều/Khoản đáp án vào câu hỏi (trừ khi người dùng thực tế có nhắc tên văn bản/mốc thời gian như "Luật Việc làm mới 2026").
2. **Xác minh 100% `unit_id` và hiệu lực thời gian (`Valid(u, t)`):**
   - Mọi `unit_id` trong `gold_citations`, `required_conditions[].supporting_citation` và `applicable_exceptions[].supporting_citation` **phải tồn tại chính xác** trong `data/processed/legal_units.jsonl`.
   - Với `Q1`–`Q5`: mọi trích dẫn bắt buộc thỏa mãn `effective_from <= event_date` và (`effective_to IS NULL` hoặc `effective_to >= event_date`).
   - Với `Q6_compare`: bắt buộc có `comparison_date != null`, và mỗi trích dẫn phải hợp lệ tại `event_date` hoặc `comparison_date`, đồng thời có ít nhất 1 trích dẫn cho mỗi mốc ngày!
3. **Chia phân tầng tái lập & khóa kín tập Test:**
   - Sử dụng thuật toán chia phân tầng theo `(category, is_underspecified)` với `RANDOM_SEED = 42` ra `data/benchmark/dev.jsonl` (50 câu) và `data/benchmark/test.jsonl` (150 câu).
   - Sau khi vượt qua **Gate 2**, tuyệt đối **KHÔNG** mở `test.jsonl` để tinh chỉnh prompt, luật phân rã hay siêu tham số trong suốt Phase 3–4 (chỉ đánh giá 1 lần cuối cùng ở Phase 5).
