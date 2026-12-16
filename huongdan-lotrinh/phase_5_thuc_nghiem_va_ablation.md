# HƯỚNG DẪN TRIỂN KHAI PHASE 5 — THỰC NGHIỆM TOÀN DIỆN, ABLATION STUDY & KIỂM ĐỊNH THỐNG KÊ

> **Mục tiêu:** Chứng minh thuyết phục bằng số liệu định lượng trên tập `test.jsonl` (150 câu đóng băng) rằng **`M5_ct_legalrag`** vượt trội có ý nghĩa thống kê so với 4 baseline (`M1–M4`) và từng thành phần (`C1`, `C2-Temporal`, `C2-Graph`, `C3-Verifier`, `C3-Corrective Loop`) đều đóng góp thực chất.
>
> **Tính công bằng tuyệt đối:** Mọi hệ thống `M1–M5` và 5 biến thể Ablation đều dùng **cùng LLM `Qwen/Qwen3-4B`** (`temperature=0.0, seed=42, enable_thinking=False`), **cùng corpus 3,976 đơn vị**, **cùng BGE-M3 + BGE-Reranker-v2-m3**, và **cùng 9 chỉ số đánh giá**.

---

## Các bước triển khai Phase 5 (`P5.1` → `P5.5`)

| Bước | Nội dung | Sản phẩm đầu ra |
|---|---|---|
| **P5.1** | Chạy chính thức **`M5_ct_legalrag`** trên `dev.jsonl` (50) & `test.jsonl` (150) bằng Kaggle Dual-T4 vLLM, tổng hợp **Main Table (M1 → M5)** | `experiments/results/main_results.csv`, MLflow runs |
| **P5.2** | Chạy **Ablation Study (6 cấu hình)** trên `test.jsonl`: Full M5, `w/o Decomposition (C1)`, `w/o Temporal (C2)`, `w/o Graph (C2)`, `w/o Verifier (C3)`, `w/o Corrective Loop (C3)` | `experiments/results/ablation_results.csv` |
| **P5.3** | Phân rã điểm theo **6 nhóm câu hỏi** (`Q1–Q6`), **vai trò** (`employee`/`employer`/`both`), nhóm **thiếu dữ kiện** (`Underspecified`), và **kiểm định Paired Bootstrap (`n=10,000, α=0.05`)** | `experiments/results/category_breakdown.csv`, `experiments/results/statistical_significance.json` |
| **P5.4** | Báo cáo thực nghiệm & phân tích lỗi sâu của `M5` (so sánh ca trước–sau cải thiện từ `M4 → M5`) | `docs/08_phase5_experiments_and_ablation.md` |
| **P5.5** | Trích xuất mẫu ngẫu nhiên phân tầng **30 câu** (ẩn tên mô hình) phục vụ đánh giá con người (*Legal Correctness*, *Condition Completeness*, *Clarity* thang 1–5) | `experiments/results/human_eval_sample_30.csv` |

---

## Lệnh chạy tổng hợp sau khi Kaggle Dual-T4 hoàn tất

```powershell
# 1. Tải toàn bộ 7 file dự đoán Phase 5 (M5 dev/test + 5 Ablations test) từ Kaggle
uvx --from kaggle --with six kaggle kernels output vanngothu/ct-legalrag-phase5-m5-ablation -p results/kaggle_phase5

# 2. Chấm 9 chỉ số, log 7 runs lên MLflow, chạy Paired Bootstrap (n=10,000) và xuất toàn bộ bảng CSV + báo cáo
uv run python scripts/score_and_report_phase5.py --preds-dir results/kaggle_phase5
```

---

## Checklist Gate 5 (trước khi sang Phase 6 Demo & Viết báo cáo)
- [x] Có đủ bảng kết quả chính (`M1–M5`) và bảng Ablation Study (6 biến thể) trên `test.jsonl` (`experiments/results/main_results.csv`, `ablation_results.csv`).
- [x] Có kiểm định thống kê Paired Bootstrap (`n=10,000, α=0.05`) với `p-value` và khoảng tin cậy 95% CI (`experiments/results/statistical_significance.json`).
- [x] Có phân tích theo 6 nhóm câu hỏi + 3 vai trò + ca thiếu dữ kiện (`experiments/results/category_breakdown.csv`, `notebooks/02_statistical_analysis.ipynb`).
- [x] Có file mẫu đánh giá con người 30 câu ẩn danh (`experiments/results/human_eval_sample_30.csv`) + quy trình chấm (`experiments/results/human_eval_protocol.md`).
