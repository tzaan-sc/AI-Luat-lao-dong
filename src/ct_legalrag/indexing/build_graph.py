"""Nạp & kiểm chứng Temporal Legal Knowledge Graph trên Neo4j (Phase 2 — P2.4).

Đọc 3 tệp đã kiểm định từ P2.2–P2.3:
  - `data/processed/legal_units.jsonl` (3,956 :LegalUnit)
  - `data/processed/legal_ontology_nodes.jsonl` (Document, Event, Condition, Exception)
  - `data/processed/legal_relations.jsonl` (4,891 cạnh thuộc 9 loại quan hệ)

Tạo đủ Constraints + Temporal Indexes theo `data/schemas/knowledge_graph_schema.md`,
nạp theo lô (batched UNWIND), và chạy tự động bộ kiểm chứng Cypher thời gian & ngoại lệ.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from neo4j import Driver, GraphDatabase

from ct_legalrag.config import Settings, get_settings

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
UNITS_PATH = PROCESSED_DIR / "legal_units.jsonl"
ONTOLOGY_NODES_PATH = PROCESSED_DIR / "legal_ontology_nodes.jsonl"
RELATIONS_PATH = PROCESSED_DIR / "legal_relations.jsonl"

LABEL_ID_KEY: dict[str, str] = {
    "LegalDocument": "doc_code",
    "LegalUnit": "unit_id",
    "LegalEvent": "event_id",
    "LegalCondition": "condition_id",
    "LegalException": "exception_id",
}

ALLOWED_REL_TYPES: set[str] = {
    "CONTAINS",
    "AMENDS",
    "REPLACES",
    "GUIDES",
    "REFERENCES",
    "EXCEPTION_OF",
    "REQUIRES_CONDITION",
    "HAS_EXCEPTION",
    "GOVERNED_BY",
}

SCHEMA_STATEMENTS: list[str] = [
    (
        "CREATE CONSTRAINT legal_doc_code IF NOT EXISTS "
        "FOR (d:LegalDocument) REQUIRE d.doc_code IS UNIQUE"
    ),
    (
        "CREATE CONSTRAINT legal_unit_id IF NOT EXISTS "
        "FOR (u:LegalUnit) REQUIRE u.unit_id IS UNIQUE"
    ),
    (
        "CREATE CONSTRAINT legal_event_id IF NOT EXISTS "
        "FOR (e:LegalEvent) REQUIRE e.event_id IS UNIQUE"
    ),
    (
        "CREATE CONSTRAINT legal_condition_id IF NOT EXISTS "
        "FOR (c:LegalCondition) REQUIRE c.condition_id IS UNIQUE"
    ),
    (
        "CREATE CONSTRAINT legal_exception_id IF NOT EXISTS "
        "FOR (ex:LegalException) REQUIRE ex.exception_id IS UNIQUE"
    ),
    (
        "CREATE INDEX legal_unit_temporal IF NOT EXISTS "
        "FOR (u:LegalUnit) ON (u.effective_from, u.effective_to, u.status)"
    ),
    (
        "CREATE INDEX legal_unit_doc_art IF NOT EXISTS "
        "FOR (u:LegalUnit) ON (u.doc_code, u.article_number)"
    ),
]


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _chunks(items: list[Any], size: int) -> list[list[Any]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def create_driver(settings: Settings | None = None) -> Driver:
    cfg = settings or get_settings()
    driver = GraphDatabase.driver(
        cfg.neo4j_uri,
        auth=(cfg.neo4j_user, cfg.neo4j_password),
    )
    driver.verify_connectivity()
    return driver


def reset_graph(driver: Driver, database: str = "neo4j") -> None:
    """Xóa sạch toàn bộ nút/cạnh cũ trước khi nạp lại từ đầu."""
    with driver.session(database=database) as session:
        session.run("MATCH (n) DETACH DELETE n").consume()


def ensure_schema(driver: Driver, database: str = "neo4j") -> None:
    """Tạo toàn bộ Unique Constraints và Temporal Indexes trên Neo4j."""
    with driver.session(database=database) as session:
        for stmt in SCHEMA_STATEMENTS:
            session.run(stmt).consume()


def load_graph_to_neo4j(
    driver: Driver,
    *,
    database: str = "neo4j",
    units_path: Path = UNITS_PATH,
    nodes_path: Path = ONTOLOGY_NODES_PATH,
    relations_path: Path = RELATIONS_PATH,
    reset: bool = True,
    batch_size: int = 500,
) -> dict[str, Any]:
    """Nạp toàn bộ 5 loại nút và 9 loại cạnh vào Neo4j theo lô."""
    units = _load_jsonl(units_path)
    onto_nodes = _load_jsonl(nodes_path)
    relations = _load_jsonl(relations_path)

    if reset:
        reset_graph(driver, database=database)
    ensure_schema(driver, database=database)

    # 1. Nạp các nút Ontology (:LegalDocument, :LegalEvent, :LegalCondition, :LegalException)
    nodes_by_label: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in onto_nodes:
        lbl = n["label"]
        if lbl not in LABEL_ID_KEY:
            raise ValueError(f"Nhãn nút không hợp lệ: {lbl}")
        props = dict(n["properties"])
        props[LABEL_ID_KEY[lbl]] = n["id"]
        nodes_by_label[lbl].append(props)

    with driver.session(database=database) as session:
        for lbl, rows in nodes_by_label.items():
            id_key = LABEL_ID_KEY[lbl]
            cypher = (
                f"UNWIND $rows AS row "
                f"MERGE (n:{lbl} {{{id_key}: row.{id_key}}}) "
                f"SET n += row"
            )
            session.run(cypher, rows=rows).consume()

        # 2. Nạp 3,956 nút :LegalUnit (khớp schema: level + title)
        unit_rows: list[dict[str, Any]] = []
        for u in units:
            row = dict(u)
            row["level"] = u["hierarchy_level"]
            row["title"] = u.get("article_title")
            unit_rows.append(row)

        unit_cypher = (
            "UNWIND $rows AS row "
            "MERGE (u:LegalUnit {unit_id: row.unit_id}) "
            "SET u += row"
        )
        for batch in _chunks(unit_rows, batch_size):
            session.run(unit_cypher, rows=batch).consume()

        # 3. Nạp 4,891 cạnh nhóm theo (source_label, type, target_label)
        edges_by_triple: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for rel in relations:
            sl, rtype, tl = rel["source_label"], rel["type"], rel["target_label"]
            if (
                sl not in LABEL_ID_KEY
                or tl not in LABEL_ID_KEY
                or rtype not in ALLOWED_REL_TYPES
            ):
                raise ValueError(f"Quan hệ không hợp lệ: {(sl, rtype, tl)}")
            edges_by_triple[(sl, rtype, tl)].append(
                {
                    "source_id": rel["source_id"],
                    "target_id": rel["target_id"],
                    "properties": rel.get("properties", {}),
                }
            )

        for (sl, rtype, tl), rows in edges_by_triple.items():
            sk = LABEL_ID_KEY[sl]
            tk = LABEL_ID_KEY[tl]
            edge_cypher = (
                f"UNWIND $rows AS row "
                f"MATCH (a:{sl} {{{sk}: row.source_id}}) "
                f"MATCH (b:{tl} {{{tk}: row.target_id}}) "
                f"MERGE (a)-[r:{rtype}]->(b) "
                f"SET r += row.properties"
            )
            for batch in _chunks(rows, batch_size):
                session.run(edge_cypher, rows=batch).consume()

    return {
        "expected_nodes": len(units) + len(onto_nodes),
        "expected_edges": len(relations),
    }


def query_event_at_date(
    driver: Driver,
    event_id: str,
    event_date: str,
    *,
    database: str = "neo4j",
) -> dict[str, Any]:
    """Chạy truy vấn Cypher chuẩn theo thời gian (mẫu Mục 4 knowledge_graph_schema.md)."""
    cypher = """
    MATCH (ev:LegalEvent {event_id: $event_id})
    OPTIONAL MATCH (ev)-[:REQUIRES_CONDITION]->(c:LegalCondition)-[:GOVERNED_BY]->(u1:LegalUnit)
    WHERE u1.effective_from <= $event_date
      AND (u1.effective_to IS NULL OR u1.effective_to >= $event_date)
    OPTIONAL MATCH (ev)-[:HAS_EXCEPTION]->(ex:LegalException)-[:GOVERNED_BY]->(u2:LegalUnit)
    WHERE u2.effective_from <= $event_date
      AND (u2.effective_to IS NULL OR u2.effective_to >= $event_date)
    RETURN ev.event_id AS event_id,
           ev.name_vi AS event_name,
           collect(DISTINCT u1.unit_id) AS condition_units,
           collect(DISTINCT u2.unit_id) AS exception_units
    """
    with driver.session(database=database) as session:
        rec = session.run(cypher, event_id=event_id, event_date=event_date).single()
        if rec is None:
            raise ValueError(f"Không tìm thấy LegalEvent: {event_id}")
        return {
            "event_id": rec["event_id"],
            "event_name": rec["event_name"],
            "condition_units": sorted(u for u in rec["condition_units"] if u),
            "exception_units": sorted(u for u in rec["exception_units"] if u),
        }


def verify_temporal_graph(
    driver: Driver,
    *,
    database: str = "neo4j",
    expected_nodes: int | None = None,
    expected_edges: int | None = None,
) -> dict[str, Any]:
    """Chạy 4 bài kiểm chứng Cypher bắt buộc của Gate 2 (+ mốc 2021 & HĐLĐ điện tử)."""
    report: dict[str, Any] = {"tests": {}, "all_passed": True}

    with driver.session(database=database) as session:
        # --- TEST 1: Cấu trúc nút/cạnh & kiểm tra không thất thoát cạnh ---
        node_counts = {
            r["label"]: r["cnt"]
            for r in session.run(
                "MATCH (n) RETURN labels(n)[0] AS label, count(n) AS cnt ORDER BY label"
            )
        }
        edge_counts = {
            r["type"]: r["cnt"]
            for r in session.run(
                "MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS cnt ORDER BY type"
            )
        }
        total_nodes = sum(node_counts.values())
        total_edges = sum(edge_counts.values())
        t1_ok = (
            len(node_counts) == 5
            and len(edge_counts) == 9
            and (expected_nodes is None or total_nodes == expected_nodes)
            and (expected_edges is None or total_edges == expected_edges)
        )
        report["tests"]["test1_structure"] = {
            "passed": t1_ok,
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "nodes": node_counts,
            "edges": edge_counts,
        }

        # --- TEST 2: Ngoại lệ thai sản 7 tháng tại 2026-08-15 ---
        res_er = query_event_at_date(
            driver, "employer_unilateral_termination", "2026-08-15", database=database
        )
        c_set = set(res_er["condition_units"])
        e_set = set(res_er["exception_units"])
        t2_ok = (
            "45-2019-QH14:v2021:Art36:Cl1" in c_set
            and "45-2019-QH14:v2021:Art36:Cl2" in c_set
            and "145-2020-ND-CP:v2021:Art07:Cl2" in c_set
            and not any(u.startswith("10-2012-QH13") for u in c_set | e_set)
            and "45-2019-QH14:v2021:Art37:Cl3" in e_set
            and "45-2019-QH14:v2021:Art137:Cl3" in e_set
            and "45-2019-QH14:v2026-07:Art139:Cl1" in e_set
            and "45-2019-QH14:v2021:Art139:Cl1" not in e_set
        )
        report["tests"]["test2_exceptions_2026_08_15"] = {
            "passed": t2_ok,
            "condition_units": res_er["condition_units"],
            "exception_units": res_er["exception_units"],
        }

        # --- TEST 3: Mốc BHTN 2025-10-01 (Luật 38/2013) vs 2026-03-01 (Luật 74/2025) ---
        bhtn_2025 = query_event_at_date(
            driver, "unemployment_benefit", "2025-10-01", database=database
        )
        bhtn_2026 = query_event_at_date(
            driver, "unemployment_benefit", "2026-03-01", database=database
        )
        all_2025 = bhtn_2025["condition_units"] + bhtn_2025["exception_units"]
        all_2026 = bhtn_2026["condition_units"] + bhtn_2026["exception_units"]
        t3_ok = (
            len(all_2025) > 0
            and all(u.startswith("38-2013-QH13") for u in all_2025)
            and len(all_2026) > 0
            and all(u.startswith("74-2025-QH15") for u in all_2026)
        )
        report["tests"]["test3_temporal_bhtn_2025_vs_2026"] = {
            "passed": t3_ok,
            "at_2025_10_01": all_2025,
            "at_2026_03_01": all_2026,
        }

        # --- TEST 4: Mốc Điều 139 thai sản 2026-06-15 (6 tháng) vs 2026-07-15 (7 tháng) ---
        q_art139 = """
        MATCH (u:LegalUnit {
            doc_code: '45-2019-QH14',
            article_number: '139',
            level: 'Clause',
            clause_number: '1'
        })
        WHERE u.effective_from <= $event_date
          AND (u.effective_to IS NULL OR u.effective_to >= $event_date)
        RETURN u.unit_id AS unit_id, u.version_tag AS version_tag, u.text AS text
        """
        r_june = [dict(r) for r in session.run(q_art139, event_date="2026-06-15")]
        r_july = [dict(r) for r in session.run(q_art139, event_date="2026-07-15")]
        amends_139 = [
            dict(r)
            for r in session.run(
                "MATCH (n:LegalUnit)-[r:AMENDS]->(o:LegalUnit) "
                "WHERE n.article_number = '139' "
                "RETURN n.unit_id AS new_id, o.unit_id AS old_id, "
                "r.effective_date AS effective_date"
            )
        ]
        t4_ok = (
            len(r_june) == 1
            and r_june[0]["unit_id"] == "45-2019-QH14:v2021:Art139:Cl1"
            and "07 tháng" not in r_june[0]["text"]
            and len(r_july) == 1
            and r_july[0]["unit_id"] == "45-2019-QH14:v2026-07:Art139:Cl1"
            and "07 tháng" in r_july[0]["text"]
            and len(amends_139) >= 1
        )
        report["tests"]["test4_temporal_art139_june_vs_july_2026"] = {
            "passed": t4_ok,
            "at_2026_06_15": [r["unit_id"] for r in r_june],
            "at_2026_07_15": [r["unit_id"] for r in r_july],
            "amends_links": amends_139,
        }

        # --- TEST 5 (Mở rộng): Mốc BLLĐ 2012 vs 2019 & HĐLĐ điện tử 337/2025 ---
        ee_2020 = query_event_at_date(
            driver, "employee_unilateral_termination", "2020-06-01", database=database
        )
        ec_2025 = query_event_at_date(
            driver, "electronic_contract_termination", "2025-12-01", database=database
        )
        ec_2026 = query_event_at_date(
            driver, "electronic_contract_termination", "2026-02-01", database=database
        )
        ec_2025_all = ec_2025["condition_units"] + ec_2025["exception_units"]
        t5_ok = (
            len(ee_2020["condition_units"]) > 0
            and all(u.startswith("10-2012-QH13") for u in ee_2020["condition_units"])
            and not any(u.startswith("337-2025-ND-CP") for u in ec_2025_all)
            and "337-2025-ND-CP:v2026:Art09:Cl1" in ec_2026["condition_units"]
            and "337-2025-ND-CP:v2026:Art09:Cl3" in ec_2026["condition_units"]
        )
        report["tests"]["test5_bonus_blld2012_and_econtract2026"] = {
            "passed": t5_ok,
            "ee_at_2020_06_01": ee_2020["condition_units"],
            "econtract_at_2025_12_01": ec_2025["condition_units"],
            "econtract_at_2026_02_01": ec_2026["condition_units"],
        }

    report["all_passed"] = all(t["passed"] for t in report["tests"].values())
    return report
