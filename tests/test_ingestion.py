"""Kiểm thử chất lượng Corpus & Temporal Legal Relations (Phase 2 — P2.2 & P2.3)."""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
NODES_PATH = PROJECT_ROOT / "data" / "processed" / "legal_ontology_nodes.jsonl"
RELATIONS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_relations.jsonl"


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _is_valid_at(unit: dict, event_date: str) -> bool:
    eff_from = unit["effective_from"]
    eff_to = unit["effective_to"]
    return eff_from <= event_date and (eff_to is None or eff_to >= event_date)


def test_legal_units_exist_and_unique_ids() -> None:
    units = _load_jsonl(UNITS_PATH)
    assert len(units) >= 3900
    ids = [u["unit_id"] for u in units]
    assert len(ids) == len(set(ids)), "Phát hiện unit_id trùng lặp trong legal_units.jsonl"


def test_temporal_versions_art139_maternity() -> None:
    """Kiểm tra mốc 01/07/2026 của Điều 139 (nghỉ thai sản con thứ 2 = 07 tháng)."""
    units = {u["unit_id"]: u for u in _load_jsonl(UNITS_PATH)}
    old_u = units["45-2019-QH14:v2021:Art139:Cl1"]
    new_u = units["45-2019-QH14:v2026-07:Art139:Cl1"]

    assert _is_valid_at(old_u, "2026-06-15") is True
    assert _is_valid_at(new_u, "2026-06-15") is False
    assert _is_valid_at(old_u, "2026-07-15") is False
    assert _is_valid_at(new_u, "2026-07-15") is True
    assert "07 tháng" in new_u["text"]
    assert "07 tháng" not in old_u["text"]


def test_temporal_versions_unemployment_law_2013_vs_2025() -> None:
    """Kiểm tra mốc 01/01/2026 giữa Luật Việc làm 38/2013 và Luật Việc làm 74/2025."""
    units = {u["unit_id"]: u for u in _load_jsonl(UNITS_PATH)}
    law2013 = units["38-2013-QH13:v2015:Art49:Cl1"]
    law2025 = units["74-2025-QH15:v2026:Art38:Cl1:Pta"]
    wait2025 = units["74-2025-QH15:v2026:Art39:Cl3"]

    assert _is_valid_at(law2013, "2025-10-01") is True
    assert _is_valid_at(law2025, "2025-10-01") is False
    assert _is_valid_at(law2013, "2026-03-01") is False
    assert _is_valid_at(law2025, "2026-03-01") is True
    assert "đủ điều kiện hưởng lương hưu" in law2025["text"]
    assert "ngày làm việc thứ 11" in wait2025["text"]


def test_temporal_versions_econtract_and_blld_2012() -> None:
    """Kiểm tra NĐ 337/2025 (từ 01/01/2026) và BLLĐ 2012 (đến 31/12/2020)."""
    units = {u["unit_id"]: u for u in _load_jsonl(UNITS_PATH)}
    econtract = units["337-2025-ND-CP:v2026:Art09:Cl3"]
    blld2012 = units["10-2012-QH13:v2013:Art37:Cl1"]
    blld2019 = units["45-2019-QH14:v2021:Art35:Cl1"]
    art154_8a = units["45-2019-QH14:v2026-01:Art154:Cl8a"]
    nd145_7b = units["145-2020-ND-CP:v2021:Art07:Cl2:Ptb"]

    assert _is_valid_at(econtract, "2025-12-31") is False
    assert _is_valid_at(econtract, "2026-01-01") is True
    assert _is_valid_at(blld2012, "2020-12-31") is True
    assert _is_valid_at(blld2012, "2021-01-01") is False
    assert _is_valid_at(blld2019, "2021-01-01") is True
    assert _is_valid_at(art154_8a, "2026-01-01") is True
    assert "một phần tư" in nd145_7b["text"]


def test_zero_dangling_edges_and_all_9_relation_types() -> None:
    """Kiểm định 0 cạnh mồ côi và đủ toàn bộ 9 loại quan hệ theo knowledge_graph_schema.md."""
    units = _load_jsonl(UNITS_PATH)
    nodes = _load_jsonl(NODES_PATH)
    rels = _load_jsonl(RELATIONS_PATH)

    valid_by_label: dict[str, set[str]] = {"LegalUnit": {u["unit_id"] for u in units}}
    for n in nodes:
        valid_by_label.setdefault(n["label"], set()).add(n["id"])

    expected_types = {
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
    found_types = set()
    for r in rels:
        found_types.add(r["type"])
        assert r["source_id"] in valid_by_label[r["source_label"]], f"Dangling source: {r}"
        assert r["target_id"] in valid_by_label[r["target_label"]], f"Dangling target: {r}"

    assert expected_types.issubset(found_types), f"Thiếu loại cạnh: {expected_types - found_types}"
