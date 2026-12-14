"""Kiểm thử Bộ đánh giá 9 chỉ số & Mock Evaluation Runner (Phase 3 — P3.2)."""

from __future__ import annotations

from ct_legalrag.evaluation.eval_runner import (
    BENCH_DIR,
    UNITS_PATH,
    load_jsonl,
    mock_oracle_predict,
    run_evaluation,
)
from ct_legalrag.evaluation.metrics import (
    compute_citation_metrics,
    compute_mrr,
    compute_recall_at_k,
    compute_temporal_accuracy,
    evaluate_prediction,
)
from ct_legalrag.evaluation.schemas import PredictionRecord


def test_hierarchical_recall_and_mrr_respect_temporal_version() -> None:
    gold = ["45-2019-QH14:v2026-07:Art139:Cl1", "45-2019-QH14:v2021:Art37:Cl3"]
    # Bản cũ v2021:Art139 KHÔNG được khớp với v2026-07:Art139!
    retrieved_wrong_ver = ["45-2019-QH14:v2021:Art139:Cl1", "45-2019-QH14:v2021:Art37"]
    assert compute_recall_at_k(retrieved_wrong_ver, gold, 5) == 0.5
    assert compute_mrr(retrieved_wrong_ver, gold) == 0.5  # khớp ở rank 2 (Art37 cha của Art37:Cl3)


def test_citation_hallucination_and_temporal_accuracy() -> None:
    unit_map = {u["unit_id"]: u for u in load_jsonl(UNITS_PATH)}
    item_2026 = {
        "id": "T1",
        "category": "Q5_temporal",
        "event_date": "2026-03-01",
        "comparison_date": None,
        "gold_citations": ["74-2025-QH15:v2026:Art38:Cl1:Pta"],
    }
    # Trích nhầm luật hết hiệu lực 38-2013 cho sự kiện 2026-03-01 -> temporal_accuracy = 0.0
    t_acc_bad = compute_temporal_accuracy(
        ["38-2013-QH13:v2015:Art49:Cl1"], [], item_2026, unit_map
    )
    assert t_acc_bad == 0.0

    # Trích 1 điều bịa không tồn tại -> hallucinated_citation_rate = 0.5
    cit_m = compute_citation_metrics(
        cited=["74-2025-QH15:v2026:Art38:Cl1:Pta", "FAKE-DOC:v1:Art99"],
        gold=["74-2025-QH15:v2026:Art38:Cl1:Pta"],
        retrieved=["74-2025-QH15:v2026:Art38:Cl1:Pta"],
        unit_map=unit_map,
    )
    assert cit_m["hallucinated_citation_rate"] == 0.5
    assert cit_m["citation_recall"] == 1.0


def test_mock_oracle_scores_perfect_on_dev_subset() -> None:
    unit_map = {u["unit_id"]: u for u in load_jsonl(UNITS_PATH)}
    dev_items = load_jsonl(BENCH_DIR / "dev.jsonl")[:10]
    for it in dev_items:
        pred = mock_oracle_predict(it)
        scores = evaluate_prediction(pred, it, unit_map)
        assert scores["recall@5"] == 1.0
        assert scores["mrr"] == 1.0
        assert scores["temporal_accuracy"] == 1.0
        assert scores["citation_f1"] == 1.0
        assert scores["hallucinated_citation_rate"] == 0.0
        assert scores["answer_accuracy"] == 1.0
        if scores["condition_coverage"] is not None:
            assert scores["condition_coverage"] == 1.0
        if scores["exception_coverage"] is not None:
            assert scores["exception_coverage"] == 1.0

    # Kiểm tra hệ thống rỗng phải bị điểm 0
    bad_pred = PredictionRecord(id=dev_items[0]["id"], system_name="empty")
    bad_scores = evaluate_prediction(bad_pred, dev_items[0], unit_map)
    assert bad_scores["recall@5"] == 0.0
    assert bad_scores["citation_f1"] == 0.0


def test_run_evaluation_end_to_end_no_mlflow() -> None:
    res = run_evaluation(
        system_name="mock_smoke",
        predict_fn=mock_oracle_predict,
        split="dev",
        limit=5,
        log_mlflow=False,
    )
    ov = res["summary"]["overall"]
    assert ov["num_samples"] == 5
    assert ov["recall@5"] == 1.0
    assert ov["temporal_accuracy"] == 1.0
    assert ov["answer_accuracy"] == 1.0
