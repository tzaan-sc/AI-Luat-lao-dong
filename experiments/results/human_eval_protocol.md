# Quy trình Đánh giá Con người Ẩn danh (P5.4 — Blinded Human Evaluation)

## 1. Thiết kế lấy mẫu
- **File mẫu:** `experiments/results/human_eval_sample_30.csv`
- **Quy mô:** 30 câu lấy mẫu ngẫu nhiên phân tầng (`seed = 42`, đúng 5 câu cho mỗi nhóm `Q1_lookup`, `Q2_condition`, `Q3_exception`, `Q4_multihop`, `Q5_temporal`, `Q6_compare`) từ `data/benchmark/test.jsonl`.
- **Thiết kế ẩn danh (Blinded A/B):** Hai hệ thống đối chứng (`M4_temporal_rag` vs `M5_ct_legalrag`) được xáo trộn ngẫu nhiên vào cột `system_A` / `system_B` (cột `blind_order` ẩn khi chấm, chỉ mở khóa khi tổng hợp kết quả).

## 2. Thang chấm điểm (1–5)
1. **Legal Correctness (Tính đúng pháp lý & hiệu lực thời gian):**
   - `5`: Kết luận hoàn toàn đúng luật đang có hiệu lực tại `event_date`, căn cứ chuẩn xác.
   - `3`: Đúng hướng chính nhưng còn sai sót chi tiết nhỏ hoặc chưa rõ ràng.
   - `1`: Kết luận sai luật hoặc áp dụng văn bản hết hiệu lực.
2. **Condition & Exception Completeness (Tính đầy đủ điều kiện & ngoại lệ):**
   - `5`: Rà soát đầy đủ mọi điều kiện bắt buộc và ngoại lệ/nhóm bảo vệ liên quan (hoặc nêu rõ dữ kiện còn thiếu).
   - `3`: Nêu được điều kiện chính nhưng bỏ sót điều kiện phụ hoặc ngoại lệ ẩn.
   - `1`: Bỏ sót điều kiện cốt lõi làm sai lệch hướng tư vấn.
3. **Clarity & Actionability (Mạch lạc, có cấu trúc, dễ đối chiếu):**
   - `5`: Trình bày rõ cấu trúc 5 phần, dễ kiểm chứng theo điều khoản.
   - `1`: Rời rạc, khó đối chiếu nguồn luật.
4. **Preference (`preferred_A_or_B_or_Tie`):** Chọn phương án tư vấn hữu ích và đáng tin cậy hơn (`A`, `B`, hoặc `Tie`).

## 3. Tổng hợp độ đồng thuận & xác thực chỉ số tự động
- Khi có ≥ 2 người chấm độc lập (VD: sinh viên + giảng viên/cử nhân luật), tính **Cohen's Kappa** trên cột `preferred_A_or_B_or_Tie` và **Spearman ρ** giữa điểm `Condition Completeness` do người chấm với chỉ số tự động `Condition Coverage` + `Exception Coverage` để xác thực giá trị đo lường của đóng góp C4.
