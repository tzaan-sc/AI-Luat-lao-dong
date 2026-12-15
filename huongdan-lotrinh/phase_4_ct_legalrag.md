# HƯỚNG DẪN TRIỂN KHAI PHASE 4 — PHƯƠNG PHÁP ĐỀ XUẤT `CT-LegalRAG (M5)`

> **Mục tiêu cốt lõi:** Giải quyết triệt để **4 cơ chế lỗi** đã đo được ở `P3.7` trên `dev.jsonl` của 4 baseline M1–M4 (`Answer Acc` bị nghẽn ở 45–52% dù `M4` đạt 95.5–98.4% Temporal Acc; `Underspecified` M4 sai 5/5; `Exc. Cov` M4 tụt còn 63.9%) bằng kiến trúc 5 module **CT-LegalRAG (C1 + C2 + C3)** dùng cùng LLM `Qwen/Qwen3-4B`.
>
> **Nguyên tắc kỷ luật nghiên cứu (Anti-Leakage):** Mọi tinh chỉnh prompt, luật phân rã, trọng số truy xuất ở Phase 4 **CHỈ** được kiểm thử trên `data/benchmark/dev.jsonl` (50 câu). Tuyệt đối **KHÔNG** mở hay tinh chỉnh theo `data/benchmark/test.jsonl` (150 câu — chỉ chạy đánh giá 1 lần duy nhất ở Phase 5).

---

## Kiến trúc 5 Module của `M5 CT-LegalRAG`

```
User Query
  │
  ▼
[P4.1] Module 1: Query Understanding (`reasoning/query_understanding.py`)
       ├─ actor_role (employee | employer | both)
       ├─ question_intent (COMPLIANCE_CHECK | FACTUAL_LOOKUP | TEMPORAL_COMPARISON)
       ├─ legal_events (1–2 sự kiện chuẩn trong Ontology 9 LegalEvent)
       ├─ event_date + comparison_date (Regex nâng cao + LLM, xử lý mốc cận biên)
       └─ extracted_facts (sự kiện thực tế đã cho trong tình huống)
  │
  ▼
[P4.2] Module 2: Graph-guided Condition & Exception Decomposition — C1 (`reasoning/condition_extractor.py`)
       ├─ Truy vấn Neo4j / Ontology: LegalEvent -> REQUIRES_CONDITION -> LegalCondition
       ├─ Truy vấn Neo4j / Ontology: LegalEvent -> HAS_EXCEPTION -> LegalException
       ├─ Lọc điều khoản `governed_by` còn hiệu lực tại event_date (và comparison_date)
       └─ Sinh danh sách sub-queries nhắm riêng từng điều kiện & ngoại lệ ẩn
  │
  ▼
[P4.3] Module 3: Hybrid Temporal Graph Retrieval — C2 (`retrieval/ct_retriever.py`)
       ├─ Main query: Dense (Qdrant BGE-M3) + Sparse (BM25) + Temporal Filter (1 hoặc 2 lát cắt)
       ├─ Sub-queries + Ontology Seed Units: kéo chắc chắn điều khoản điều kiện & ngoại lệ
       ├─ Temporal-aware Graph Expansion (1–2 hop trên GUIDES, REFERENCES, EXCEPTION_OF, AMENDS, REPLACES)
       └─ BGE-Reranker-v2-m3 + Condition-Coverage Slot Reservation -> map `req_id -> evidence`
  │
  ▼
[P4.4] Module 4: Condition & Exception Verification + Corrective Loop — C3 (`reasoning/verifier.py`)
       ├─ Đối chiếu từng Condition (`SATISFIED | VIOLATED | MISSING_INFO | NOT_APPLICABLE`)
       ├─ Đối chiếu từng Exception (`TRIGGERED_VIOLATED | TRIGGERED_WAIVED | MISSING_INFO | NOT_APPLICABLE`)
       ├─ Corrective Retrieval Loop (tối đa 1 vòng) nếu điều kiện/ngoại lệ quan trọng thiếu bằng chứng
       └─ Deterministic Legal Consistency Guard:
          • FACTUAL_LOOKUP / TEMPORAL_COMPARISON -> FACTUAL_EXPLANATION
          • Bất kỳ ngoại lệ cấm nào TRIGGERED_VIOLATED -> ILLEGAL
          • Bất kỳ điều kiện bắt buộc nào VIOLATED (không được miễn) -> ILLEGAL
          • Còn điều kiện bắt buộc MISSING_INFO -> CONDITIONAL_NEED_INFO (chặn đoán liều!)
  │
  ▼
[P4.5] Module 5: Structured Verified Answer Generation (`generation/answer_generator.py`)
       ├─ Tổng hợp 5 mục mạch lạc từ Condition-Evidence Matrix (không nhồi raw chunk lộn xộn)
       └─ Citation Post-check: loại bỏ / chuẩn hóa mọi `unit_id` không nằm trong tập bằng chứng hợp lệ
```

---

## Chi tiết từng bước & Kiểm thử (P4.1 → P4.6)

| Bước | File chính | Đóng góp | Tiêu chí kiểm định trên `dev.jsonl` |
|---|---|---|---|
| **P4.1** | `src/ct_legalrag/reasoning/query_understanding.py` | Tiền đề C1/C2 | Accuracy `event_date` & `comparison_date` > 95%; phân loại đúng `question_intent` & `legal_events` |
| **P4.2** | `src/ct_legalrag/reasoning/condition_extractor.py` | **C1** | Hỗ trợ 2 chiến lược `graph_guided` vs `prompt_only`; bao phủ > 90% điều kiện & ngoại lệ trên `dev` |
| **P4.3** | `src/ct_legalrag/retrieval/ct_retriever.py` | **C2** | `Recall@5`, `Recall@10`, `MRR`, `Temporal Acc` vượt M4 trên `dev.jsonl` |
| **P4.4** | `src/ct_legalrag/reasoning/verifier.py` | **C3** | Matrix + Corrective Loop + Consistency Guard pass 100% unit tests ca biên |
| **P4.5** | `src/ct_legalrag/generation/answer_generator.py` & `src/ct_legalrag/pipeline/ct_legalrag.py` | **M5 Full** | Chạy end-to-end 5 module + hỗ trợ đầy đủ cờ Ablation Study cho Phase 5 |
| **P4.6** | `scripts/eval_p4_dev_components.py`, `configs/experiment.yaml`, `tests/test_ct_legalrag.py` | **Gate 4** | Toàn bộ unit test PASS; chốt cấu hình `configs/experiment.yaml` trước khi chạy `M5` trên Kaggle GPU |

---

## Lệnh chạy kiểm thử nhanh trên máy local

```powershell
# 1. Chạy toàn bộ bộ unit test (bao gồm Phase 2, Phase 3 và 5 module Phase 4)
uv run pytest -v

# 2. Đánh giá định lượng P4.1 (Query Understanding), P4.2 (C1 Coverage) và P4.3 (C2 Retrieval vs M4) trên dev.jsonl
uv run python scripts/eval_p4_dev_components.py
```

---

## Checklist Gate 4 (trước khi sang Phase 5 chạy `test.jsonl` & Ablation Study)
- [x] Cả 5 module M5 cài đặt hoàn chỉnh, có cờ bật/tắt phục vụ 6 cấu hình Ablation Study ở `P5.2`.
- [x] `tests/test_ct_legalrag.py` pass 100% (`25/25` pytest toàn repo).
- [x] Đánh giá trên `dev.jsonl` chứng minh P4.1 `event_date` đạt **100%** (`50/50`), P4.1 `Q6 dual-date` đạt **100%** (`6/6`), P4.1 `intent` đạt **100%** (`50/50`), P4.2 `graph_guided` đạt **93.7%** Condition / **90.0%** Exception Recall (vs `0.0%` prompt-only), và P4.3 `CT-Retriever` đạt `R@5 = 70.2%`, `Temporal Acc = 100.0%` (vượt M4 `65.9%` / `95.5%` ngay cả khi chưa dùng Dense/Rerank GPU!).
- [x] Cấu hình `M5` chốt đóng băng trong `configs/experiment.yaml` (chưa chạm `test.jsonl`).
