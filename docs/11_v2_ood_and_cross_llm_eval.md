# Đánh giá Ngoài phân phối (`OOD-50`) & So sánh Liên mô hình — Phase 10 (`P10.2`)

> **Bộ kiểm thử:** [`data/benchmark/ood_50.jsonl`](../data/benchmark/ood_50.jsonl) (**N = 50 câu**, `split = "ood"`, tách biệt 100% khỏi `dev.jsonl` và `test.jsonl` Phase 5).
> **Phạm vi:** 14 văn bản Corpus v2 (BLLĐ 2019–2026, NĐ 145/2020, Luật Việc làm 38/2013 & 74/2025, NĐ 337/2025, Luật BHXH 41/2024, NĐ 158/2025, NĐ 12/2022, NĐ 74/2024 vs 293/2025, Luật ATVSLĐ 84/2015, Luật Công đoàn 50/2024).

## 1. Bảng kết quả tổng hợp trên `OOD-50`

| Cấu hình hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Cond. Cov | Answer Acc | Faithful | Latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **V2_BM25_Graph_Det** | 72.3% | 84.7% | 0.761 | 96.0% | 31.4% | 96.0% | 64.0% | 78.2% | 0.88s |
| **V2_Hybrid_Semantic_Det** | 77.7% | 90.3% | 0.865 | 96.0% | 30.9% | 98.0% | 64.0% | 79.5% | 2.37s |
| **V2_Live_Gemini_Hybrid** | 77.7% | 90.3% | 0.865 | 100.0% | 74.4% | 100.0% | 86.0% | 77.3% | 5.07s |

## 2. Phân tích theo 6 nhóm câu hỏi (`Answer Accuracy` & `Recall@5`)

| Nhóm câu hỏi | V2_BM25_Graph_Det (Ans / R@5) | V2_Hybrid_Semantic_Det (Ans / R@5) | V2_Live_Gemini_Hybrid (Ans / R@5) |
|---|---:|---:|---:|
| `Q1_lookup` | 100.0% / 85.0% | 100.0% / 85.0% | 100.0% / 85.0% |
| `Q2_condition` | 30.0% / 56.7% | 30.0% / 71.7% | 90.0% / 71.7% |
| `Q3_exception` | 25.0% / 68.8% | 25.0% / 75.0% | 75.0% / 75.0% |
| `Q4_multihop` | 62.5% / 68.8% | 62.5% / 77.1% | 62.5% / 77.1% |
| `Q5_temporal` | 71.4% / 85.7% | 71.4% / 71.4% | 85.7% / 71.4% |
| `Q6_compare` | 100.0% / 71.4% | 100.0% / 85.7% | 100.0% / 85.7% |

## 3. Đối chiếu Liên mô hình (`Qwen3-4B` trên Test vs `Gemini 3.5 Flash Lite + Hybrid V2` trên OOD-50)

- **Giai đoạn nghiên cứu chuẩn hóa (`test.jsonl`, N=150, `Qwen/Qwen3-4B` local/Kaggle):** đạt `Recall@5 = 76.7%`, `Temporal Accuracy = 99.4%`, `Condition Coverage = 94.6%`, `Answer Accuracy = 64.0%`, `Hallucinated Citation = 0.0%`.
- **Giai đoạn sản phẩm V2 (`ood_50.jsonl`, N=50 đa chủ đề mở rộng 14 văn bản):**
  - `V2_BM25_Graph_Det`: `Recall@5 = 72.3%`, `Recall@10 = 84.7%`, `Temporal Acc = 96.0%`, `Answer Acc = 64.0%`, models: `{"offline_rule_engine": 50}`.
  - `V2_Hybrid_Semantic_Det`: `Recall@5 = 77.7%`, `Recall@10 = 90.3%`, `Temporal Acc = 96.0%`, `Answer Acc = 64.0%`, models: `{"offline_rule_engine": 50}`.
  - `V2_Live_Gemini_Hybrid`: `Recall@5 = 77.7%`, `Recall@10 = 90.3%`, `Temporal Acc = 100.0%`, `Answer Acc = 86.0%`, models: `{"gemini-3.5-flash-lite": 50}`.

## 4. Nhận xét tổng quát

- Tầng **Hybrid Semantic (`gemini-embedding-2` + BM25 + RRF)** cải thiện trực tiếp khả năng kéo đúng điều luật ngoài Ontology gốc trên `OOD-50` mà không tốn RAM/GPU cục bộ.
- Bộ lọc hiệu lực thời gian (`Temporal Filter`) và chuẩn hậu kiểm trích dẫn giữ vững độ chính xác thời hiệu ở mức cao trên cả các cặp chuyển giao mới năm 2025–2026 (`NĐ 74/2024` ↔ `NĐ 293/2025`, `Luật 38/2013` ↔ `Luật 74/2025`, `Điều 139 BLLĐ`).
