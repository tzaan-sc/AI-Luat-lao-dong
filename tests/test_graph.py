"""Kiểm thử tích hợp Temporal Legal Knowledge Graph trên Neo4j (Phase 2 — P2.4)."""

from __future__ import annotations

import pytest
from neo4j.exceptions import ServiceUnavailable

from ct_legalrag.config import get_settings
from ct_legalrag.indexing.build_graph import (
    ONTOLOGY_NODES_PATH,
    RELATIONS_PATH,
    UNITS_PATH,
    create_driver,
    verify_temporal_graph,
)


def _count_lines(path) -> int:
    return sum(1 for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip())


def test_neo4j_temporal_graph_verification() -> None:
    """Xác minh đồ thị Neo4j đã nạp đủ nút/cạnh và pass 5/5 kiểm chứng Cypher."""
    settings = get_settings()
    try:
        driver = create_driver(settings)
    except (ServiceUnavailable, OSError) as exc:
        pytest.skip(f"Neo4j chưa chạy tại {settings.neo4j_uri}: {exc}")

    expected_nodes = _count_lines(UNITS_PATH) + _count_lines(ONTOLOGY_NODES_PATH)
    expected_edges = _count_lines(RELATIONS_PATH)
    try:
        report = verify_temporal_graph(
            driver,
            database=settings.neo4j_database,
            expected_nodes=expected_nodes,
            expected_edges=expected_edges,
        )
        assert report["all_passed"] is True, f"Kiểm chứng Cypher thất bại: {report}"
        assert report["tests"]["test1_structure"]["total_nodes"] == expected_nodes
        assert report["tests"]["test1_structure"]["total_edges"] == expected_edges
    finally:
        driver.close()
