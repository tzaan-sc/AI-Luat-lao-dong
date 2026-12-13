"""Kiểm thử tích hợp Temporal Legal Knowledge Graph trên Neo4j (Phase 2 — P2.4)."""

from __future__ import annotations

import pytest
from neo4j.exceptions import ServiceUnavailable

from ct_legalrag.config import get_settings
from ct_legalrag.indexing.build_graph import create_driver, verify_temporal_graph


def test_neo4j_temporal_graph_verification() -> None:
    """Xác minh đồ thị Neo4j đã nạp đủ nút/cạnh và pass 5/5 kiểm chứng Cypher."""
    settings = get_settings()
    try:
        driver = create_driver(settings)
    except (ServiceUnavailable, OSError) as exc:
        pytest.skip(f"Neo4j chưa chạy tại {settings.neo4j_uri}: {exc}")

    try:
        report = verify_temporal_graph(driver, database=settings.neo4j_database)
        assert report["all_passed"] is True, f"Kiểm chứng Cypher thất bại: {report}"
        assert report["tests"]["test1_structure"]["total_nodes"] == 4006
        assert report["tests"]["test1_structure"]["total_edges"] == 4891
    finally:
        driver.close()
