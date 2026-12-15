"""Unit tests toàn diện cho 5 module CT-LegalRAG (Phase 4: P4.1–P4.6)."""

from __future__ import annotations

from ct_legalrag.generation.answer_generator import sanitize_citations
from ct_legalrag.pipeline.ct_legalrag import ABLATION_PRESETS, CTLegalRAGPipeline, build_ct_config
from ct_legalrag.reasoning.condition_extractor import ConditionExtractor, OntologyKnowledgeBase
from ct_legalrag.reasoning.query_understanding import (
    QueryAnalysis,
    QueryUnderstandingModule,
    extract_temporal_dates,
)
from ct_legalrag.reasoning.verifier import (
    ConditionVerificationItem,
    ConditionVerifier,
    ExceptionVerificationItem,
    derive_consistent_verdict,
)
from ct_legalrag.retrieval.ct_retriever import CTTemporalGraphRetriever


def test_p41_boundary_date_not_overwritten() -> None:
    """Ca biên BENCH_169: 'Ngày 28/06/2026 (trước mốc 01/07/2026)' phải giữ 2026-06-28."""
    q = "Ngày 28/06/2026 (trước mốc 01/07/2026), phòng nhân sự cần cập nhật quy chế nội bộ về thời gian nghỉ thai sản khi sinh con thứ hai như thế nào?"
    ev_date, cmp_date, is_exp = extract_temporal_dates(q)
    assert ev_date == "2026-06-28"
    assert cmp_date is None
    assert is_exp is True

    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    analysis = qu.analyze(q)
    assert analysis.question_intent == "FACTUAL_LOOKUP"
    assert "maternity_art139" in analysis.mentioned_special_topics


def test_p41_temporal_comparison_dual_dates() -> None:
    q = "So sánh điều kiện loại trừ hưởng trợ cấp thất nghiệp giữa tháng 10/2025 (Luật 38/2013) và tháng 03/2026 (Luật 74/2025)?"
    ev_date, cmp_date, _ = extract_temporal_dates(q)
    assert ev_date >= "2026-01-01"
    assert cmp_date is not None and cmp_date <= "2025-12-31"

    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    analysis = qu.analyze(q)
    assert analysis.question_intent == "TEMPORAL_COMPARISON"
    assert "unemployment_benefit" in analysis.legal_events


def test_p42_graph_guided_temporal_filtering_and_strategy_diff() -> None:
    kb = OntologyKnowledgeBase()
    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    ext_graph = ConditionExtractor(ontology_kb=kb, strategy="graph_guided")
    ext_prompt = ConditionExtractor(ontology_kb=kb, strategy="prompt_only")

    # 1. Trước 01/07/2026 -> chỉ lấy Art139 v2021, KHÔNG lấy v2026-07
    q_before = "Ngày 10/06/2026 chị Lan sinh con thứ hai thì được nghỉ thai sản mấy tháng?"
    plan_before = ext_graph.decompose(q_before, qu.analyze(q_before))
    assert "45-2019-QH14:v2021:Art139:Cl1" in plan_before.graph_seed_unit_ids
    assert "45-2019-QH14:v2026-07:Art139:Cl1" not in plan_before.graph_seed_unit_ids

    # 2. Sau 01/07/2026 -> chỉ lấy Art139 v2026-07, KHÔNG lấy v2021
    q_after = "Ngày 20/08/2026 chị Thảo sinh con thứ hai thì được nghỉ thai sản mấy tháng?"
    plan_after = ext_graph.decompose(q_after, qu.analyze(q_after))
    assert "45-2019-QH14:v2026-07:Art139:Cl1" in plan_after.graph_seed_unit_ids
    assert "45-2019-QH14:v2021:Art139:Cl1" not in plan_after.graph_seed_unit_ids

    # 3. Graph-guided sinh nhiều seed_unit_ids hơn prompt_only offline
    plan_prompt = ext_prompt.decompose(q_after, qu.analyze(q_after))
    assert len(plan_after.graph_seed_unit_ids) > len(plan_prompt.graph_seed_unit_ids)


def test_p43_ct_retriever_dual_date_and_temporal_guard() -> None:
    kb = OntologyKnowledgeBase()
    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    ext = ConditionExtractor(ontology_kb=kb, strategy="graph_guided")
    ret = CTTemporalGraphRetriever(final_top_k=10, enable_temporal_filter=True)

    # Câu so sánh 2 mốc BHTN -> phải truy xuất được cả 74-2025 và 38-2013 trong top-10
    q_cmp = "So sánh điều kiện hưởng trợ cấp thất nghiệp giữa tháng 12/2025 (Luật 38/2013) và tháng 03/2026 (Luật 74/2025)?"
    an = qu.analyze(q_cmp)
    plan = ext.decompose(q_cmp, an)
    bundle = ret.retrieve(q_cmp, an, plan)
    uids = [p["unit_id"] for p in bundle.passages]
    assert any(u.startswith("74-2025-QH15:") for u in uids)
    assert any(u.startswith("38-2013-QH13:") for u in uids)

    # Câu đơn mốc 2026 -> KHÔNG được lọt điều khoản BLLĐ 2012 hết hiệu lực
    q_2026 = "Tháng 05/2026 công ty đơn phương chấm dứt hợp đồng lao động 24 tháng với nhân viên đang nghỉ ốm có hợp pháp không?"
    an2 = qu.analyze(q_2026)
    plan2 = ext.decompose(q_2026, an2)
    bundle2 = ret.retrieve(q_2026, an2, plan2)
    assert all(not p["unit_id"].startswith("10-2012-QH13:") for p in bundle2.passages)


def test_p44_consistency_guard_edge_cases() -> None:
    # Edge 1: Ngoại lệ cấm (thai sản Điều 37) vi phạm -> bắt buộc ILLEGAL dù điều kiện khác SATISFIED
    an_comp = QueryAnalysis(question_intent="COMPLIANCE_CHECK", event_date="2026-05-10")
    conds_ok = [
        ConditionVerificationItem(condition_id="C_ER_LEGAL_GROUND", description="Căn cứ", is_mandatory=True, status="SATISFIED"),
        ConditionVerificationItem(condition_id="C_ER_NOTICE_PERIOD", description="Báo trước", category="notice_period", is_mandatory=True, status="SATISFIED"),
    ]
    excs_preg = [
        ExceptionVerificationItem(exception_id="E_MATERNITY_AND_CHILD_UNDER_12M", description="Mang thai", effect="prohibits_termination", status="TRIGGERED_VIOLATED"),
    ]
    v1, _ = derive_consistent_verdict(an_comp, conds_ok, excs_preg, "LEGAL")
    assert v1 == "ILLEGAL"

    # Edge 2: Ngoại lệ miễn báo trước (Điều 35.2 nợ lương) -> hóa giải VIOLATED ở notice_period -> LEGAL
    conds_no_notice = [
        ConditionVerificationItem(condition_id="C_EE_UNILATERAL_GROUND_AND_NOTICE", description="Báo trước", category="notice_period", is_mandatory=True, status="VIOLATED"),
    ]
    excs_waived = [
        ExceptionVerificationItem(exception_id="E_EMPLOYEE_NO_NOTICE_NEEDED", description="Nợ lương miễn báo trước", effect="waives_notice", status="TRIGGERED_WAIVED"),
    ]
    v2, _ = derive_consistent_verdict(an_comp, conds_no_notice, excs_waived, "ILLEGAL")
    assert v2 == "LEGAL"

    # Edge 3: Thiếu dữ kiện ở điều kiện bắt buộc (Underspecified) -> bắt buộc CONDITIONAL_NEED_INFO
    conds_missing = [
        ConditionVerificationItem(condition_id="C_ER_LEGAL_GROUND", description="Căn cứ", is_mandatory=True, status="MISSING_INFO"),
        ConditionVerificationItem(condition_id="C_ER_NOTICE_PERIOD", description="Báo trước", category="notice_period", is_mandatory=True, status="MISSING_INFO"),
    ]
    v3, _ = derive_consistent_verdict(an_comp, conds_missing, [], "LEGAL")
    assert v3 == "CONDITIONAL_NEED_INFO"

    # Edge 4: Câu hỏi tra cứu quy định chung -> bắt buộc FACTUAL_EXPLANATION
    an_lookup = QueryAnalysis(question_intent="FACTUAL_LOOKUP", event_date="2026-05-10")
    v4, _ = derive_consistent_verdict(an_lookup, conds_ok, [], "LEGAL")
    assert v4 == "FACTUAL_EXPLANATION"


def test_p44_corrective_retrieval_loop_adds_missing_unit() -> None:
    kb = OntologyKnowledgeBase()
    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    ext = ConditionExtractor(ontology_kb=kb, strategy="graph_guided")
    ret = CTTemporalGraphRetriever(final_top_k=6, enable_temporal_filter=True)
    verifier = ConditionVerifier(llm_client=None, enable_corrective_loop=True, max_corrective_iterations=1)

    q = "Tháng 05/2026 công ty đơn phương chấm dứt hợp đồng lao động với nhân viên không hoàn thành KPI."
    an = qu.analyze(q)
    plan = ext.decompose(q, an)
    # Giả lập bundle thiếu toàn bộ bằng chứng ban đầu
    from ct_legalrag.retrieval.ct_retriever import RetrievedEvidenceBundle

    empty_bundle = RetrievedEvidenceBundle(passages=[], evidence_by_target={}, dates_queried=[an.event_date])
    updated, rounds_run, added_uids = verifier.run_corrective_retrieval(plan, empty_bundle, an, ret)
    assert rounds_run == 1
    assert len(added_uids) >= 1
    assert len(updated.passages) == len(added_uids)


def test_p45_citation_postcheck_repairs_version_and_blocks_hallucination() -> None:
    kb = OntologyKnowledgeBase()
    retrieved = [
        "45-2019-QH14:v2021:Art36:Cl2",
        "45-2019-QH14:v2021:Art37:Cl3",
        "10-2012-QH13:v2013:Art38:Cl2",
    ]
    raw_cited = [
        "45-2019-QH14:v2019:Art36:Cl2",  # version typo -> phải sửa thành v2021
        "45-2019-QH14:v2021:Art999",    # hallucination -> phải loại bỏ
        "10-2012-QH13:v2013:Art38:Cl2", # hết hiệu lực năm 2026 -> phải loại bỏ
    ]
    cleaned = sanitize_citations(
        raw_cited,
        retrieved,
        None,
        kb.unit_map,
        allowed_dates=["2026-05-14"],
        enable_temporal_filter=True,
        enable_postcheck=True,
    )
    assert "45-2019-QH14:v2021:Art36:Cl2" in cleaned
    assert "45-2019-QH14:v2021:Art999" not in cleaned
    assert "10-2012-QH13:v2013:Art38:Cl2" not in cleaned


def test_p46_all_ablation_presets_run_offline() -> None:
    sample_item = {
        "id": "SMOKE_001",
        "query": "Ngày 15/05/2026, công ty đơn phương chấm dứt hợp đồng lao động 24 tháng với nhân viên đang mang thai có hợp pháp không?",
    }
    for preset in ABLATION_PRESETS:
        cfg = build_ct_config(preset)
        pipe = CTLegalRAGPipeline(config=cfg, offline_mode=True)
        pred = pipe.predict(sample_item)
        assert pred.id == "SMOKE_001"
        assert pred.system_name == preset
        assert len(pred.retrieved_unit_ids) > 0
        assert len(pred.cited_unit_ids) > 0
