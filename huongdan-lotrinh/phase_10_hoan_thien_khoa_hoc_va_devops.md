# Hướng dẫn triển khai PHASE 10: Hoàn thiện Giá trị Công bố Khoa học & Vận hành Bền vững (P10.1 – P10.4)

> **Mục tiêu:** Khép kín toàn bộ quy trình kiểm chứng khoa học ngoài phân phối (`OOD-50`), hoàn thiện bộ công cụ thống kê Human Evaluation (`Cohen's Kappa`, `Spearman ρ`), tự động hóa theo dõi & nâng cấp phiên bản văn bản pháp luật sau năm 2026 (`v2027-01`), và đóng gói **LaoĐộngAI** sẵn sàng triển khai Production với Docker Compose, Rate-Limiting, Structured Logging & GitHub Actions CI.

---

## 1. Tổng quan 4 hạng mục Phase 10

| Mục | Tệp mã nguồn / Hạ tầng | Mục tiêu & Giá trị |
| :--- | :--- | :--- |
| **P10.1** | `scripts/compute_human_eval.py`<br>`experiments/results/human_eval_sample_30.csv`<br>`docs/09_final_research_report.md` | Tính **Cohen's Kappa**, % đồng thuận giữa 2 chuyên gia chấm mù trên 30 ca (A vs B) và tương quan **Spearman** với `Condition Coverage` / `Answer Accuracy`; xuất sẵn báo cáo tổng hợp khi nhận phiếu chấm |
| **P10.2** | `data/benchmark/ood_50.jsonl`<br>`scripts/build_ood_50.py`<br>`scripts/evaluate_ood_50.py`<br>`docs/11_v2_ood_and_cross_llm_eval.md` | Bộ kiểm thử **50 tình huống ngoài phân phối (`OOD-50`)** độc lập hoàn toàn với `test.jsonl`, phủ rộng 13+ văn bản V2 (làm thêm giờ, thử việc, lương tối thiểu 2025 vs 2026, NĐ 12/2022, BHXH 41/2024, TNLĐ 84/2015, Công đoàn 50/2024, HĐLĐ điện tử 337/2025, tranh chấp lao động) & đánh giá kiến trúc CT-LegalRAG V2 |
| **P10.3** | `scripts/check_legal_updates.py` | Kiểm tra tính toàn vẹn hiệu lực thời gian toàn kho Corpus v2, đối chiếu trực tuyến tình trạng văn bản trên Cổng TTĐT Chính phủ (`--check-remote`) và hỗ trợ nâng cấp nhanh phiên bản sửa đổi (`--plan-amendment` / `--apply-amendment`) tự đóng `effective_to` bản cũ và nối cạnh `AMENDS`/`REPLACES` |
| **P10.4** | `Dockerfile.backend`, `Dockerfile.frontend`<br>`frontend/nginx.conf`, `docker-compose.prod.yml`<br>`.github/workflows/ci.yml`<br>`src/ct_legalrag/api/main.py` | Đóng gói Production 1 lệnh (`docker compose -f docker-compose.prod.yml up -d`), bổ sung **Rate-Limiting theo IP** + **Structured JSON Request Logging** phía server và CI tự động (`ruff` + `pytest` + `vitest` + `vite build`) |

---

## 2. Hướng dẫn chạy nhanh từng công cụ

```powershell
# P10.1: Xuất biểu mẫu trống cho người chấm 1 & 2, hoặc tính Kappa/Spearman sau khi chấm xong
uv run python scripts/compute_human_eval.py --summary-out experiments/results/human_eval_summary.md

# P10.2: Sinh + kiểm định OOD-50 và chạy đánh giá pipeline V2 (BM25 + Graph vs Hybrid Semantic V2)
uv run python scripts/build_ood_50.py
uv run python scripts/evaluate_ood_50.py --report-out docs/11_v2_ood_and_cross_llm_eval.md

# P10.3: Kiểm tra toàn vẹn hiệu lực văn bản pháp luật (offline & tùy chọn --check-remote)
uv run python scripts/check_legal_updates.py

# P10.4: Kiểm tra build Production với Docker Compose (khi muốn chạy bản đóng gói)
docker compose -f docker-compose.prod.yml build
```

---

## 3. Quy tắc khoa học & bảo mật

- **Không ngụy tạo số liệu đánh giá người chấm:** `scripts/compute_human_eval.py` chỉ tính toán trên phiếu chấm thực tế có dữ liệu hợp lệ do 2 người chấm độc lập điền vào (hoặc tạo phiếu trống tách 2 rater); báo cáo ghi rõ trạng thái chờ điền nếu chưa có chữ ký chấm.
- **Không rò rỉ Benchmark cũ:** `data/benchmark/ood_50.jsonl` dùng `split: "ood"`, tách biệt hoàn toàn cả ID (`OOD_001`–`OOD_050`) lẫn nội dung khỏi `dev.jsonl` (50 câu) và `test.jsonl` (150 câu) Phase 5.
