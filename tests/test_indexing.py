"""Kiểm thử tầng Indexing (BM25 + Temporal Vector Filter helpers) — Phase 3 P3.1."""

from __future__ import annotations

from ct_legalrag.indexing.build_bm25 import (
    DEFAULT_BM25_PATH,
    UNITS_PATH,
    LegalBM25Index,
    tokenize_legal_vi,
)
from ct_legalrag.indexing.build_vector_index import unit_id_to_uuid


def test_legal_vietnamese_tokenizer_preserves_statutes_and_durations() -> None:
    toks = tokenize_legal_vi("Theo Điều 36 khoản 2 Nghị định 145/2020/NĐ-CP báo trước 07 tháng và 120 ngày")
    assert "điều_36" in toks
    assert "khoản_2" in toks
    assert "145_2020_nđ-cp" in toks
    assert "7_tháng" in toks
    assert "120_ngày" in toks


def test_bm25_temporal_filtering_exact_cutoffs() -> None:
    idx = (
        LegalBM25Index.load(DEFAULT_BM25_PATH)
        if DEFAULT_BM25_PATH.exists()
        else LegalBM25Index.build_from_jsonl(UNITS_PATH)
    )
    # 1. Truy vấn BHTN tại 2025-10-01 -> KHÔNG được chứa 74-2025-QH15
    r_2025 = idx.search("điều kiện hưởng trợ cấp thất nghiệp lương hưu", top_k=10, event_date="2025-10-01")
    assert len(r_2025) > 0
    assert all(r["doc_code"] != "74-2025-QH15" for r in r_2025)

    # 2. Truy vấn BHTN tại 2026-03-01 -> KHÔNG được chứa 38-2013-QH13
    r_2026 = idx.search("điều kiện hưởng trợ cấp thất nghiệp đủ điều kiện lương hưu", top_k=10, event_date="2026-03-01")
    assert len(r_2026) > 0
    assert all(r["doc_code"] != "38-2013-QH13" for r in r_2026)

    # 3. Truy vấn Điều 139 nghỉ thai sản con thứ hai tại 2026-08-01 -> trả bản v2026-07
    r_mat = idx.search("nghỉ thai sản sinh con thứ hai 07 tháng", top_k=5, event_date="2026-08-01")
    assert any(r["unit_id"].startswith("45-2019-QH14:v2026-07:Art139") for r in r_mat)
    assert all(not r["unit_id"].startswith("45-2019-QH14:v2021:Art139") for r in r_mat)


def test_unit_id_to_uuid_deterministic() -> None:
    u1 = unit_id_to_uuid("45-2019-QH14:v2021:Art36:Cl2:Pta")
    u2 = unit_id_to_uuid("45-2019-QH14:v2021:Art36:Cl2:Pta")
    u3 = unit_id_to_uuid("45-2019-QH14:v2026-07:Art139:Cl1")
    assert u1 == u2
    assert u1 != u3


def test_date_extraction_and_rrf_for_baselines() -> None:
    from ct_legalrag.retrieval.baselines import extract_dates_from_query, reciprocal_rank_fusion

    ev, cmp = extract_dates_from_query("So sánh giữa tháng 10/2025 và tháng 03/2026?")
    assert ev == "2026-03-15"
    assert cmp == "2025-10-15"

    ev2, cmp2 = extract_dates_from_query("Ngày 18/07/2026 chị Mai sinh con thứ hai")
    assert ev2 == "2026-07-18"
    assert cmp2 is None

    fused = reciprocal_rank_fusion(
        [[{"unit_id": "A"}, {"unit_id": "B"}], [{"unit_id": "B"}, {"unit_id": "C"}]],
        k=60,
        top_n=3,
    )
    assert fused[0]["unit_id"] == "B"
