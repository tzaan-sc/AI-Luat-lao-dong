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


def test_neo4j_p7_2_synced_13_events_and_legal_separation() -> None:
    """Xác minh P7.2: Neo4j đồng bộ >= 13 sự kiện, có overtime_work và tách bạch Điều 37 khỏi kỷ luật sa thải."""
    settings = get_settings()
    try:
        driver = create_driver(settings)
    except (ServiceUnavailable, OSError) as exc:
        pytest.skip(f"Neo4j chưa chạy tại {settings.neo4j_uri}: {exc}")

    try:
        with driver.session(database=settings.neo4j_database) as ses:
            ev_count = ses.run("MATCH (e:LegalEvent) RETURN count(e) AS c").single()["c"]
            assert ev_count >= 13

            dismissal_rows = [
                dict(r)
                for r in ses.run(
                    "MATCH (ev:LegalEvent {event_id: 'disciplinary_dismissal'})-[r]->(n)-[:GOVERNED_BY]->(u:LegalUnit) "
                    "RETURN type(r) AS rel, coalesce(n.condition_id, n.exception_id) AS item_id, collect(u.unit_id) AS units"
                )
            ]
            d_map = {row["item_id"]: row["units"] for row in dismissal_rows}
            all_d_units = {u for row in dismissal_rows for u in row["units"]}
            assert "145-2020-ND-CP:v2021:Art70:Cl2" in d_map.get("C_DISCIPLINARY_MEETING_PROCEDURE", [])
            assert "45-2019-QH14:v2021:Art137:Cl3" in d_map.get("E_DISCIPLINARY_MATERNITY_PROTECTION", [])
            assert "45-2019-QH14:v2021:Art37:Cl3" not in all_d_units

            ot_rows = [
                dict(r)
                for r in ses.run(
                    "MATCH (ev:LegalEvent {event_id: 'overtime_work'})-[r]->(n)-[:GOVERNED_BY]->(u:LegalUnit) "
                    "RETURN type(r) AS rel, coalesce(n.condition_id, n.exception_id) AS item_id, collect(u.unit_id) AS units"
                )
            ]
            all_ot_units = {u for row in ot_rows for u in row["units"]}
            assert "45-2019-QH14:v2021:Art107:Cl2:Pta" in all_ot_units
            assert "45-2019-QH14:v2021:Art108" in all_ot_units
            assert "145-2020-ND-CP:v2021:Art59:Cl1" in all_ot_units
            assert "145-2020-ND-CP:v2021:Art60" in all_ot_units
    finally:
        driver.close()
