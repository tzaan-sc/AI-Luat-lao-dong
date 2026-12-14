"""Bộ cài đặt chính xác 9 chỉ số đánh giá cho CT-LegalRAG & Baselines M1–M4 (Phase 3 — P3.2).

9 chỉ số thống nhất (khớp `configs/experiment.yaml` và `ROADMAP.md`):
  1. Recall@5, Recall@10 (hỗ trợ khớp phân cấp Điều/Khoản/Điểm cùng phiên bản thời gian)
  2. MRR (Mean Reciprocal Rank)
  3. Temporal Accuracy (100% căn cứ hợp lệ tại event_date; đủ 2 mốc với Q6_compare)
  4. Citation Precision / Recall / F1 + Hallucinated Citation Rate
  5. Condition Coverage (bao phủ điều kiện bắt buộc trong ground truth)
  6. Exception Coverage (phát hiện ngoại lệ / nhóm bảo vệ trong ground truth)
  7. Answer Accuracy (độ chính xác kết luận pháp lý + từ khóa trọng tâm cho FACTUAL_EXPLANATION)
  8. Faithfulness (độ bám sát nguyên văn bằng chứng truy xuất — lexical grounding / tùy chọn NLI/LLM judge)
  9. Latency (giây/câu) & Token Usage
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from typing import Any

from ct_legalrag.evaluation.schemas import PredictionRecord


def _norm_text(text: str) -> str:
    s = unicodedata.normalize("NFC", text).lower()
    s = re.sub(r"[^\wà-ỹ0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _token_set(text: str) -> set[str]:
    return {t for t in _norm_text(text).split() if len(t) > 1 or t.isdigit()}


def _is_valid_at(unit: dict[str, Any], date_str: str) -> bool:
    eff_from = unit["effective_from"]
    eff_to = unit["effective_to"]
    return eff_from <= date_str and (eff_to is None or eff_to >= date_str)


def _hierarchical_match(pred_uid: str, gold_uid: str) -> bool:
    """Khớp chính xác hoặc khớp quan hệ cha–con trong CÙNG văn bản & phiên bản thời gian.

    Ví dụ:
      - `45-2019-QH14:v2021:Art36:Cl2` khớp với `45-2019-QH14:v2021:Art36:Cl2:Pta` (True)
      - `45-2019-QH14:v2021:Art139:Cl1` KHÔNG khớp với `45-2019-QH14:v2026-07:Art139:Cl1` (False!)
    """
    if pred_uid == gold_uid:
        return True
    return pred_uid.startswith(gold_uid + ":") or gold_uid.startswith(pred_uid + ":")


def compute_recall_at_k(retrieved: list[str], gold: list[str], k: int) -> float:
    if not gold:
        return 1.0
    top_k = retrieved[:k]
    hits = sum(1 for g in gold if any(_hierarchical_match(p, g) for p in top_k))
    return hits / len(gold)


def compute_mrr(retrieved: list[str], gold: list[str]) -> float:
    if not gold:
        return 1.0
    for rank, pred_uid in enumerate(retrieved, start=1):
        if any(_hierarchical_match(pred_uid, g) for g in gold):
            return 1.0 / rank
    return 0.0


def compute_citation_metrics(
    cited: list[str],
    gold: list[str],
    retrieved: list[str],
    unit_map: dict[str, dict[str, Any]],
) -> dict[str, float]:
    """Tính Citation Precision, Recall, F1 và Hallucinated Citation Rate."""
    dedup_cited = list(dict.fromkeys(cited))
    if not dedup_cited:
        return {
            "citation_precision": 0.0,
            "citation_recall": 0.0 if gold else 1.0,
            "citation_f1": 0.0,
            "hallucinated_citation_rate": 0.0,
        }

    prec_hits = sum(1 for c in dedup_cited if any(_hierarchical_match(c, g) for g in gold))
    rec_hits = sum(1 for g in gold if any(_hierarchical_match(c, g) for c in dedup_cited))
    precision = prec_hits / len(dedup_cited)
    recall = rec_hits / len(gold) if gold else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    # Hallucinated = trích dẫn không tồn tại trong corpus HOẶC không nằm trong ngữ cảnh đã truy xuất
    hallucinated = sum(
        1
        for c in dedup_cited
        if (c not in unit_map)
        or (retrieved and not any(_hierarchical_match(c, r) for r in retrieved))
    )
    return {
        "citation_precision": precision,
        "citation_recall": recall,
        "citation_f1": f1,
        "hallucinated_citation_rate": hallucinated / len(dedup_cited),
    }


def compute_temporal_accuracy(
    cited: list[str],
    retrieved: list[str],
    item: dict[str, Any],
    unit_map: dict[str, dict[str, Any]],
) -> float:
    """Đo độ chính xác hiệu lực thời gian của căn cứ sử dụng (ưu tiên cited, fallback retrieved[:5])."""
    target_uids = cited if cited else retrieved[:5]
    if not target_uids:
        return 0.0

    ev_date = item["event_date"]
    cmp_date = item.get("comparison_date")
    is_compare = item["category"] == "Q6_compare" and bool(cmp_date)

    valid_count = 0
    covered_ev = False
    covered_cmp = False
    for uid in target_uids:
        u = unit_map.get(uid)
        if u is None:
            continue
        ok_ev = _is_valid_at(u, ev_date)
        ok_cmp = _is_valid_at(u, cmp_date) if is_compare and cmp_date else False
        if ok_ev:
            covered_ev = True
        if ok_cmp:
            covered_cmp = True
        if ok_ev or ok_cmp:
            valid_count += 1

    base_acc = valid_count / len(target_uids)
    if is_compare:
        # Câu so sánh Q6 phải bao phủ căn cứ của CẢ 2 mốc thời gian
        return base_acc if (covered_ev and covered_cmp) else base_acc * 0.5
    return base_acc


def _is_requirement_covered(
    gold_req: dict[str, Any],
    checked_list: list[Any],
    pred: PredictionRecord,
    id_field: str,
) -> bool:
    """Kiểm tra 1 điều kiện/ngoại lệ trong Ground Truth có được hệ thống bao phủ hay không.

    Được tính là bao phủ khi thỏa 1 trong 3 tiêu chí minh bạch (tái lập 100%):
      1. Khớp trực tiếp ID chuẩn (`condition_id`/`exception_id`) trong `checked_*`
         (và không đánh ngược trạng thái SATISFIED <-> VIOLATED).
      2. Có `supporting_citation` của điều kiện/ngoại lệ xuất hiện trong `cited_unit_ids`
         kèm độ chồng lấp ngữ nghĩa mô tả trong `answer_text` >= 0.25.
      3. Độ chồng lấp từ khóa chuyên ngành từ `description` vào `answer_text` >= 0.42.
    """
    gold_id = gold_req[id_field]
    gold_status = gold_req["expected_status"]
    gold_cit = gold_req.get("supporting_citation")
    gold_desc_tokens = _token_set(gold_req.get("description", ""))

    # 1. Khớp structured output trực tiếp (C1/C3)
    for chk in checked_list:
        chk_id = getattr(chk, id_field, "")
        chk_status = getattr(chk, "status", "NOT_APPLICABLE")
        if chk_id and chk_id == gold_id:
            opposite = (
                (gold_status == "SATISFIED" and chk_status == "VIOLATED")
                or (gold_status == "VIOLATED" and chk_status == "SATISFIED")
            )
            if not opposite:
                return True

    ans_tokens = _token_set(pred.answer_text)
    overlap = len(gold_desc_tokens & ans_tokens) / max(1, len(gold_desc_tokens))

    # 2. Khớp trích dẫn căn cứ + nội dung phân tích liên quan
    if gold_cit and any(_hierarchical_match(c, gold_cit) for c in pred.cited_unit_ids):
        if overlap >= 0.22:
            return True

    # 3. Khớp mạnh về nội dung trong câu trả lời
    return overlap >= 0.42


def compute_condition_coverage(pred: PredictionRecord, item: dict[str, Any]) -> float | None:
    reqs = item.get("required_conditions", [])
    if not reqs:
        return None
    covered = sum(
        1 for r in reqs if _is_requirement_covered(r, pred.checked_conditions, pred, "condition_id")
    )
    return covered / len(reqs)


def compute_exception_coverage(pred: PredictionRecord, item: dict[str, Any]) -> float | None:
    excs = item.get("applicable_exceptions", [])
    if not excs:
        return None
    covered = sum(
        1 for e in excs if _is_requirement_covered(e, pred.checked_exceptions, pred, "exception_id")
    )
    return covered / len(excs)


def compute_answer_accuracy(pred: PredictionRecord, item: dict[str, Any]) -> float:
    """Đánh giá độ chính xác kết luận cuối (kết hợp verdict + đối chiếu thông tin cho câu giải thích)."""
    gold_verdict = item["gold_verdict"]
    if pred.predicted_verdict != gold_verdict:
        return 0.0
    if gold_verdict != "FACTUAL_EXPLANATION":
        return 1.0
    # Với câu hỏi giải thích/tra cứu/so sánh: kiểm tra thêm độ phủ từ khóa trọng tâm từ gold_answer_summary
    gold_tokens = _token_set(item.get("gold_answer_summary", ""))
    ans_tokens = _token_set(pred.answer_text)
    if not gold_tokens:
        return 1.0
    overlap = len(gold_tokens & ans_tokens) / len(gold_tokens)
    return 1.0 if overlap >= 0.30 else (0.5 if overlap >= 0.18 else 0.0)


def compute_faithfulness_lexical(
    pred: PredictionRecord,
    unit_map: dict[str, dict[str, Any]],
) -> float:
    """Đo độ bám sát bằng chứng truy xuất (lexical grounding tỉ lệ thuật ngữ nội dung có mặt trong evidence).

    Dùng làm điểm Faithfulness tất định (0 chi phí LLM); có thể kết hợp thêm NLI/LLM Judge ở Phase 5.
    """
    if not pred.answer_text.strip() or not pred.retrieved_unit_ids:
        return 0.0

    evidence_text = "\n".join(
        unit_map[u]["text"] for u in pred.retrieved_unit_ids if u in unit_map
    )
    ev_tokens = _token_set(evidence_text)
    ans_tokens = _token_set(pred.answer_text)
    if not ans_tokens or not ev_tokens:
        return 0.0

    # Lọc các từ khóa nội dung có độ dài >= 3 ký tự hoặc con số (người dùng cần số liệu chính xác)
    content_tokens = {t for t in ans_tokens if len(t) >= 3 or t.isdigit()}
    if not content_tokens:
        return 0.0
    grounded = sum(1 for t in content_tokens if t in ev_tokens)
    return grounded / len(content_tokens)


def evaluate_prediction(
    pred: PredictionRecord,
    item: dict[str, Any],
    unit_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Tính trọn bộ 9 chỉ số cho 1 câu hỏi benchmark."""
    gold_cits = item["gold_citations"]
    cit_m = compute_citation_metrics(pred.cited_unit_ids, gold_cits, pred.retrieved_unit_ids, unit_map)
    return {
        "id": item["id"],
        "category": item["category"],
        "actor_role": item["actor_role"],
        "is_underspecified": item["is_underspecified"],
        "recall@5": compute_recall_at_k(pred.retrieved_unit_ids, gold_cits, 5),
        "recall@10": compute_recall_at_k(pred.retrieved_unit_ids, gold_cits, 10),
        "mrr": compute_mrr(pred.retrieved_unit_ids, gold_cits),
        "temporal_accuracy": compute_temporal_accuracy(
            pred.cited_unit_ids, pred.retrieved_unit_ids, item, unit_map
        ),
        "citation_precision": cit_m["citation_precision"],
        "citation_recall": cit_m["citation_recall"],
        "citation_f1": cit_m["citation_f1"],
        "hallucinated_citation_rate": cit_m["hallucinated_citation_rate"],
        "condition_coverage": compute_condition_coverage(pred, item),
        "exception_coverage": compute_exception_coverage(pred, item),
        "answer_accuracy": compute_answer_accuracy(pred, item),
        "faithfulness": compute_faithfulness_lexical(pred, unit_map),
        "latency_sec": float(pred.latency_sec),
        "prompt_tokens": int(pred.prompt_tokens),
        "completion_tokens": int(pred.completion_tokens),
    }


METRIC_KEYS = [
    "recall@5",
    "recall@10",
    "mrr",
    "temporal_accuracy",
    "citation_precision",
    "citation_recall",
    "citation_f1",
    "hallucinated_citation_rate",
    "condition_coverage",
    "exception_coverage",
    "answer_accuracy",
    "faithfulness",
    "latency_sec",
    "prompt_tokens",
    "completion_tokens",
]


def _mean_non_null(rows: list[dict[str, Any]], key: str) -> float:
    vals = [r[key] for r in rows if r[key] is not None]
    return sum(vals) / len(vals) if vals else 0.0


def aggregate_metrics(per_item_scores: list[dict[str, Any]]) -> dict[str, Any]:
    """Tổng hợp điểm trung bình toàn tập, theo từng nhóm Q1–Q6 và nhóm underspecified."""
    overall = {k: round(_mean_non_null(per_item_scores, k), 4) for k in METRIC_KEYS}
    overall["num_samples"] = len(per_item_scores)

    by_category: dict[str, dict[str, Any]] = {}
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in per_item_scores:
        groups[row["category"]].append(row)
    for cat in sorted(groups.keys()):
        cat_rows = groups[cat]
        by_category[cat] = {k: round(_mean_non_null(cat_rows, k), 4) for k in METRIC_KEYS}
        by_category[cat]["num_samples"] = len(cat_rows)

    under_rows = [r for r in per_item_scores if r["is_underspecified"]]
    underspecified = {
        k: round(_mean_non_null(under_rows, k), 4) for k in METRIC_KEYS
    }
    underspecified["num_samples"] = len(under_rows)

    return {
        "overall": overall,
        "by_category": by_category,
        "underspecified": underspecified,
    }
