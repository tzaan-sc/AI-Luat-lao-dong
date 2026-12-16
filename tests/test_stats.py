"""Unit tests cho kiểm định thống kê Paired Bootstrap & Consistency helper (Phase 5)."""

from __future__ import annotations

from ct_legalrag.evaluation.stats import extract_paired_metric_vectors, paired_bootstrap_test
from ct_legalrag.generation.llm_client import extract_json_object
from ct_legalrag.reasoning.verifier import enforce_answer_consistency


def test_paired_bootstrap_detects_significant_improvement() -> None:
    a = [1.0] * 40 + [0.0] * 10
    b = [1.0] * 20 + [0.0] * 30
    res = paired_bootstrap_test(a, b, n_resamples=5000, seed=42)
    assert res["delta"] == 0.4
    assert res["ci95_low"] > 0.0
    assert res["p_value"] < 0.001
    assert res["significance"] == "***"


def test_paired_bootstrap_identical_scores_not_significant() -> None:
    a = [0.5, 1.0, 0.0, 1.0, 0.5] * 10
    res = paired_bootstrap_test(a, a, n_resamples=2000, seed=42)
    assert res["delta"] == 0.0
    assert res["p_value"] == 1.0
    assert res["significance"] == "ns"


def test_extract_paired_vectors_skips_none() -> None:
    pa = [{"id": "1", "metrics": {"exc": 1.0}}, {"id": "2", "metrics": {"exc": None}}]
    pb = [{"id": "1", "metrics": {"exc": 0.0}}, {"id": "2", "metrics": {"exc": 0.5}}]
    va, vb = extract_paired_metric_vectors(pa, pb, "exc")
    assert va == [1.0] and vb == [0.0]


def test_enforce_answer_consistency_prepends_banner_on_override() -> None:
    out = enforce_answer_consistency(
        "Công ty có thể đúng luật.",
        consistent_verdict="CONDITIONAL_NEED_INFO",
        preliminary_verdict="LEGAL",
        missing_info_questions=["Loại hợp đồng lao động là gì?"],
        cited_unit_ids=["45-2019-QH14:v2021:Art36:Cl2"],
    )
    assert "CHƯA ĐỦ DỮ KIỆN" in out
    assert "Loại hợp đồng lao động là gì?" in out


def test_extract_json_object_recovers_truncated_json() -> None:
    clipped = (
        '{\n  "preliminary_verdict": "ILLEGAL",\n'
        '  "cited_unit_ids": ["45-2019-QH14:v2021:Art37:Cl3"],\n'
        '  "checked_conditions": [{"condition_id": "C_ER_LEGAL_GROUND", "status": "SATISFIED", "citation": "45-2019-QH14:v2021:Art36:Cl1"}],\n'
        '  "checked_exceptions": [{"exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M", "status": "TRIGGERED_VIOLATED", "citation": "45-2019-QH14:v2021:Art37:Cl3"}, {"exception_id": "E_CUT'
    )
    parsed = extract_json_object(clipped)
    assert parsed["preliminary_verdict"] == "ILLEGAL"
    assert parsed["cited_unit_ids"] == ["45-2019-QH14:v2021:Art37:Cl3"]
    assert len(parsed["checked_conditions"]) == 1
    assert parsed["checked_exceptions"][0]["status"] == "TRIGGERED_VIOLATED"
