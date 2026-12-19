# Kết quả Đánh giá Con người Mù (P5.4 / P10.1 — Blinded Human Evaluation)

- **Tổng số ca lấy mẫu phân tầng (`seed=42`):** `30` ca (`M4_temporal_rag` vs `M5_ct_legalrag` ẩn danh A/B).
- **Số ca đã chấm:** Người chấm 1 = `0/30` • Người chấm 2 = `0/30`.

> **Trạng thái hiện tại:** Phiếu chấm `experiments/results/human_eval_sample_30.csv` (và 2 bản phiếu mù tách riêng `human_eval_rater_1_blind.csv`, `human_eval_rater_2_blind.csv`) đã sẵn sàng nhưng **chưa có chữ ký/điểm chấm thực tế từ người chấm độc lập**.
>
> Sau khi 2 người chấm điền cột `A_*/B_*` và `preferred_A_or_B_or_Tie`, chạy lệnh sau để cập nhật tức thì Cohen's Kappa và Spearman ρ:
> ```powershell
> uv run python scripts/compute_human_eval.py --rater1 experiments/results/human_eval_rater_1_blind.csv --rater2 experiments/results/human_eval_rater_2_blind.csv
> ```
