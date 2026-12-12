"""Trích xuất Quan hệ Pháp lý & xây dựng tệp Ontology cho Temporal Legal Graph (P2.3).

Kết hợp 2 tầng:
  1. Tầng tự động (Structural & Citation Extractor):
     - Sinh toàn bộ cạnh `CONTAINS` (LegalDocument -> Article -> Clause -> Point).
     - Quét regex dẫn chiếu nội bộ và liên văn bản tiếng Việt để sinh cạnh `REFERENCES`.
  2. Tầng Ontology kiểm duyệt 100% (`data/processed/legal_ontology_seed.yaml`):
     - Nút `:LegalDocument`, `:LegalEvent`, `:LegalCondition`, `:LegalException`.
     - Cạnh `AMENDS`, `REPLACES`, `GUIDES`, `EXCEPTION_OF`, `REQUIRES_CONDITION`,
       `HAS_EXCEPTION`, `GOVERNED_BY`.

Đầu ra:
  - `data/processed/legal_ontology_nodes.jsonl`: toàn bộ nút ngoài LegalUnit (Document, Event, Condition, Exception)
  - `data/processed/legal_relations.jsonl`: toàn bộ 9 loại cạnh của Temporal Legal Graph,
    đã kiểm định 0 cạnh mồ côi (`dangling edges = 0`).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from ct_legalrag.ingestion.parser import (
    PROCESSED_DIR,
    make_unit_id,
)

ONTOLOGY_SEED_PATH = PROCESSED_DIR / "legal_ontology_seed.yaml"
ONTOLOGY_NODES_PATH = PROCESSED_DIR / "legal_ontology_nodes.jsonl"
RELATIONS_PATH = PROCESSED_DIR / "legal_relations.jsonl"

# Ánh xạ tên gọi văn bản trong câu dẫn chiếu -> (doc_code, default_version_tag)
DOC_ALIAS_PATTERNS: list[tuple[re.Pattern[str], str, str]] = [
    (re.compile(r"45/2019/QH14", re.I), "45-2019-QH14", "v2021"),
    (re.compile(r"10/2012/QH13", re.I), "10-2012-QH13", "v2013"),
    (re.compile(r"145/2020/NĐ-CP", re.I), "145-2020-ND-CP", "v2021"),
    (re.compile(r"38/2013/QH13", re.I), "38-2013-QH13", "v2015"),
    (re.compile(r"74/2025/QH15", re.I), "74-2025-QH15", "v2026"),
    (re.compile(r"337/2025/NĐ-CP", re.I), "337-2025-ND-CP", "v2026"),
    (re.compile(r"Bộ luật Lao động", re.I), "45-2019-QH14", "v2021"),
    (re.compile(r"Luật Việc làm", re.I), "74-2025-QH15", "v2026"),
]

# Các văn bản bên ngoài corpus (khi phát hiện tên các luật này ở ngữ cảnh dẫn chiếu thì không tự gán về văn bản hiện tại)
EXTERNAL_LAW_RE = re.compile(
    r"(?:Luật\s+(?:Bảo hiểm xã hội|An toàn|Giao dịch điện tử|Doanh nghiệp|Công đoàn|"
    r"Giáo dục nghề nghiệp|Dân số|Tổ chức|Căn cước|Dữ liệu|Lưu trữ|Công nghệ thông tin|"
    r"An toàn thông tin|An ninh mạng|Tiếp cận thông tin|Đấu thầu|Đầu tư|Luật sư|Dạy nghề|"
    r"Công nghiệp công nghệ số)|"
    r"Bộ luật\s+(?:Tố tụng dân sự|Dân sự|Hình sự)|"
    r"Nghị định\s+số\s+(?!145/2020|337/2025)\d+/\d{4})",
    re.I,
)

# Regex trích xuất dẫn chiếu tiếng Việt: [điểm <x>] [khoản <y>] Điều <z>
CITATION_RE = re.compile(
    r"(?:điểm\s+([a-zđ])\s+)?"
    r"(?:khoản\s+(\d+[a-z]?)\s+)?"
    r"Điều\s+(\d+[a-z]?)",
    re.I,
)

SAME_ARTICLE_CLAUSE_RE = re.compile(
    r"(?:điểm\s+([a-zđ])\s+)?khoản\s+(\d+[a-z]?)\s+Điều\s+này",
    re.I,
)


def _resolve_target_doc(
    source_unit: dict[str, Any], trailing_window: str
) -> tuple[str, str] | None:
    """Xác định văn bản đích của một dẫn chiếu dựa trên ngữ cảnh 80 ký tự ngay sau cụm 'Điều X'."""
    src_doc = source_unit["doc_code"]
    src_ver = source_unit["version_tag"]

    # 1. Tự dẫn chiếu trong cùng văn bản
    if re.search(r"(?:Bộ luật này|Luật này|Nghị định này|Điều này)", trailing_window, re.I):
        return src_doc, src_ver

    # 2. Nếu có nhắc trực tiếp một luật nằm NGOÀI corpus 7 văn bản -> bỏ qua để tránh false positive
    if EXTERNAL_LAW_RE.search(trailing_window):
        return None

    # 3. Kiểm tra khớp rõ ràng với văn bản trong corpus
    for pat, doc_code, ver in DOC_ALIAS_PATTERNS:
        if pat.search(trailing_window):
            # Nếu văn bản cũ (2012/2013) dẫn chiếu "Bộ luật Lao động" thì ánh xạ sang BLLĐ 2012
            if doc_code == "45-2019-QH14" and src_doc in ("38-2013-QH13", "10-2012-QH13"):
                return "10-2012-QH13", "v2013"
            if doc_code == "74-2025-QH15" and src_doc in ("38-2013-QH13", "10-2012-QH13"):
                return "38-2013-QH13", "v2015"
            return doc_code, ver

    # 4. Mặc định dẫn chiếu nội bộ trong chính văn bản hiện tại (quy ước phổ biến nhất của luật VN)
    return src_doc, src_ver


def _extract_contains_edges(units: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sinh toàn bộ cạnh phân cấp CONTAINS (Document -> Article -> Clause -> Point)."""
    edges: list[dict[str, Any]] = []
    doc_art_order: Counter[str] = Counter()
    parent_child_order: Counter[str] = Counter()

    for u in units:
        uid = u["unit_id"]
        parent = u.get("parent_unit_id")
        if u["hierarchy_level"] == "Article":
            doc_code = u["doc_code"]
            doc_art_order[doc_code] += 1
            edges.append(
                {
                    "type": "CONTAINS",
                    "source_label": "LegalDocument",
                    "source_id": doc_code,
                    "target_label": "LegalUnit",
                    "target_id": uid,
                    "properties": {"order": doc_art_order[doc_code]},
                }
            )
            # 4 Điều sửa đổi năm 2026 cũng thuộc tài liệu hợp nhất 18-VBHN-VPQH
            if u["doc_code"] == "45-2019-QH14" and u["version_tag"] in ("v2026-01", "v2026-07"):
                doc_art_order["18-VBHN-VPQH"] += 1
                edges.append(
                    {
                        "type": "CONTAINS",
                        "source_label": "LegalDocument",
                        "source_id": "18-VBHN-VPQH",
                        "target_label": "LegalUnit",
                        "target_id": uid,
                        "properties": {"order": doc_art_order["18-VBHN-VPQH"]},
                    }
                )
        elif parent:
            parent_child_order[parent] += 1
            edges.append(
                {
                    "type": "CONTAINS",
                    "source_label": "LegalUnit",
                    "source_id": parent,
                    "target_label": "LegalUnit",
                    "target_id": uid,
                    "properties": {"order": parent_child_order[parent]},
                }
            )
    return edges


def _extract_reference_edges(
    units: list[dict[str, Any]], unit_ids: set[str]
) -> list[dict[str, Any]]:
    """Tự động trích xuất các cạnh REFERENCES nội bộ & liên văn bản từ text điều khoản."""
    edges: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str]] = set()

    # Chỉ trích từ đơn vị lá hoặc Article không có Clause con để tránh nhân bản quá mức cùng 1 trích dẫn
    parents_with_children = {u["parent_unit_id"] for u in units if u.get("parent_unit_id")}

    for u in units:
        uid = u["unit_id"]
        # Chạy trên mức Article (trừ khi đã có Clause) và trên mức Clause/Point
        if uid in parents_with_children and u["hierarchy_level"] == "Article":
            # Vẫn cho phép quét dòng tiêu đề/mở đầu của Article trước Khoản 1
            text_to_scan = u["text"].split("\n1.", 1)[0]
        else:
            text_to_scan = u["text"]

        # Bỏ phần tiêu đề "Điều X. ..." của chính Điều đó để không tự dẫn chiếu bản thân
        if u["hierarchy_level"] == "Article":
            lines = text_to_scan.splitlines()
            text_to_scan = "\n".join(lines[1:]) if len(lines) > 1 else ""

        if not text_to_scan:
            continue

        # 1. Dẫn chiếu 'khoản Y Điều này' / 'điểm x khoản Y Điều này'
        for m in SAME_ARTICLE_CLAUSE_RE.finditer(text_to_scan):
            pt, cl = m.group(1), m.group(2)
            cand = make_unit_id(u["doc_code"], u["version_tag"], u["article_number"], cl, pt)
            if cand not in unit_ids and pt is not None:
                cand = make_unit_id(u["doc_code"], u["version_tag"], u["article_number"], cl)
            if cand in unit_ids and cand != uid and (uid, cand) not in seen_pairs:
                seen_pairs.add((uid, cand))
                edges.append(
                    {
                        "type": "REFERENCES",
                        "source_label": "LegalUnit",
                        "source_id": uid,
                        "target_label": "LegalUnit",
                        "target_id": cand,
                        "properties": {
                            "effective_from": u["effective_from"],
                            "effective_to": u["effective_to"],
                            "context": m.group(0),
                        },
                    }
                )

        # 2. Dẫn chiếu '[điểm x] [khoản y] Điều z'
        for m in CITATION_RE.finditer(text_to_scan):
            pt, cl, art = m.group(1), m.group(2), m.group(3)
            trailing = text_to_scan[m.end() : m.end() + 85]
            resolved = _resolve_target_doc(u, trailing)
            if resolved is None:
                continue
            target_doc, target_ver = resolved

            # Nếu đơn vị nguồn thuộc phiên bản v2026-* của BLLĐ nhưng dẫn chiếu Điều khác không bị sửa -> fallback về v2021
            candidates = [make_unit_id(target_doc, target_ver, art, cl, pt)]
            if pt is not None:
                candidates.append(make_unit_id(target_doc, target_ver, art, cl))
            if cl is not None:
                candidates.append(make_unit_id(target_doc, target_ver, art))
            if target_doc == "45-2019-QH14" and target_ver != "v2021":
                candidates.append(make_unit_id("45-2019-QH14", "v2021", art, cl, pt))
                if cl is not None:
                    candidates.append(make_unit_id("45-2019-QH14", "v2021", art, cl))
                candidates.append(make_unit_id("45-2019-QH14", "v2021", art))

            target_uid = next((c for c in candidates if c in unit_ids), None)
            if target_uid and target_uid != uid and (uid, target_uid) not in seen_pairs:
                seen_pairs.add((uid, target_uid))
                snippet = text_to_scan[max(0, m.start() - 20) : min(len(text_to_scan), m.end() + 30)].replace("\n", " ")
                edges.append(
                    {
                        "type": "REFERENCES",
                        "source_label": "LegalUnit",
                        "source_id": uid,
                        "target_label": "LegalUnit",
                        "target_id": target_uid,
                        "properties": {
                            "effective_from": u["effective_from"],
                            "effective_to": u["effective_to"],
                            "context": snippet.strip(),
                        },
                    }
                )

    return edges


def build_and_save_relations(
    units: list[dict[str, Any]],
    seed_path: Path = ONTOLOGY_SEED_PATH,
    nodes_out: Path = ONTOLOGY_NODES_PATH,
    relations_out: Path = RELATIONS_PATH,
) -> dict[str, Any]:
    """Tổng hợp toàn bộ nút Ontology + 9 loại cạnh và kiểm định 0 cạnh mồ côi."""
    seed = yaml.safe_load(seed_path.read_text(encoding="utf-8"))
    unit_map = {u["unit_id"]: u for u in units}
    unit_ids = set(unit_map.keys())

    # 1. Thu thập các nút ngoài LegalUnit
    ontology_nodes: list[dict[str, Any]] = []
    valid_nodes_by_label: dict[str, set[str]] = {
        "LegalUnit": unit_ids,
        "LegalDocument": set(),
        "LegalEvent": set(),
        "LegalCondition": set(),
        "LegalException": set(),
    }

    for doc in seed["documents"]:
        valid_nodes_by_label["LegalDocument"].add(doc["doc_code"])
        ontology_nodes.append({"label": "LegalDocument", "id": doc["doc_code"], "properties": doc})

    for ev in seed["events"]:
        ev_id = ev["event_id"]
        valid_nodes_by_label["LegalEvent"].add(ev_id)
        ontology_nodes.append(
            {
                "label": "LegalEvent",
                "id": ev_id,
                "properties": {
                    "event_id": ev_id,
                    "name_vi": ev["name_vi"],
                    "actor_role": ev["actor_role"],
                    "description": ev["description"],
                },
            }
        )

    for cond in seed["conditions"]:
        cid = cond["condition_id"]
        valid_nodes_by_label["LegalCondition"].add(cid)
        ontology_nodes.append(
            {
                "label": "LegalCondition",
                "id": cid,
                "properties": {
                    "condition_id": cid,
                    "name_vi": cond["name_vi"],
                    "category": cond["category"],
                    "is_mandatory": cond["is_mandatory"],
                    "description": cond["description"],
                },
            }
        )

    for exc in seed["exceptions"]:
        eid = exc["exception_id"]
        valid_nodes_by_label["LegalException"].add(eid)
        ontology_nodes.append(
            {
                "label": "LegalException",
                "id": eid,
                "properties": {
                    "exception_id": eid,
                    "name_vi": exc["name_vi"],
                    "effect": exc["effect"],
                    "protected_group": exc["protected_group"],
                    "description": exc["description"],
                },
            }
        )

    # 2. Tập hợp 9 loại cạnh
    all_edges: list[dict[str, Any]] = []

    # (a) CONTAINS & REFERENCES tự động
    all_edges.extend(_extract_contains_edges(units))
    all_edges.extend(_extract_reference_edges(units, unit_ids))

    # (b) REQUIRES_CONDITION & HAS_EXCEPTION từ seed
    for ev in seed["events"]:
        ev_id = ev["event_id"]
        for c_ref in ev.get("conditions", []):
            all_edges.append(
                {
                    "type": "REQUIRES_CONDITION",
                    "source_label": "LegalEvent",
                    "source_id": ev_id,
                    "target_label": "LegalCondition",
                    "target_id": c_ref["condition_id"],
                    "properties": {
                        "is_mandatory": c_ref["is_mandatory"],
                        "priority": c_ref["priority"],
                    },
                }
            )
        for e_ref in ev.get("exceptions", []):
            all_edges.append(
                {
                    "type": "HAS_EXCEPTION",
                    "source_label": "LegalEvent",
                    "source_id": ev_id,
                    "target_label": "LegalException",
                    "target_id": e_ref["exception_id"],
                    "properties": {"priority": e_ref["priority"]},
                }
            )

    # (c) GOVERNED_BY cho Condition & Exception (kế thừa effective_from/to chính xác từ LegalUnit đích)
    for cond in seed["conditions"]:
        cid = cond["condition_id"]
        for target_uid in cond.get("governed_by", []):
            if target_uid not in unit_map:
                raise ValueError(f"Curated GOVERNED_BY hỏng ở Condition {cid} -> {target_uid}")
            tu = unit_map[target_uid]
            all_edges.append(
                {
                    "type": "GOVERNED_BY",
                    "source_label": "LegalCondition",
                    "source_id": cid,
                    "target_label": "LegalUnit",
                    "target_id": target_uid,
                    "properties": {
                        "effective_from": tu["effective_from"],
                        "effective_to": tu["effective_to"],
                    },
                }
            )

    for exc in seed["exceptions"]:
        eid = exc["exception_id"]
        for target_uid in exc.get("governed_by", []):
            if target_uid not in unit_map:
                raise ValueError(f"Curated GOVERNED_BY hỏng ở Exception {eid} -> {target_uid}")
            tu = unit_map[target_uid]
            all_edges.append(
                {
                    "type": "GOVERNED_BY",
                    "source_label": "LegalException",
                    "source_id": eid,
                    "target_label": "LegalUnit",
                    "target_id": target_uid,
                    "properties": {
                        "effective_from": tu["effective_from"],
                        "effective_to": tu["effective_to"],
                    },
                }
            )

    # (d) AMENDS, REPLACES, GUIDES, EXCEPTION_OF từ seed
    for item in seed.get("amends_edges", []):
        all_edges.append(
            {
                "type": "AMENDS",
                "source_label": "LegalUnit",
                "source_id": item["source_id"],
                "target_label": "LegalUnit",
                "target_id": item["target_id"],
                "properties": {
                    "effective_date": item["effective_date"],
                    "amending_doc_code": item["amending_doc_code"],
                    "summary": item["summary"],
                },
            }
        )

    for item in seed.get("replaces_edges", []):
        all_edges.append(
            {
                "type": "REPLACES",
                "source_label": item.get("source_label", "LegalUnit"),
                "source_id": item["source_id"],
                "target_label": item.get("target_label", "LegalUnit"),
                "target_id": item["target_id"],
                "properties": {
                    "effective_date": item["effective_date"],
                    "summary": item["summary"],
                },
            }
        )

    for item in seed.get("guides_edges", []):
        all_edges.append(
            {
                "type": "GUIDES",
                "source_label": "LegalUnit",
                "source_id": item["source_id"],
                "target_label": "LegalUnit",
                "target_id": item["target_id"],
                "properties": {
                    "effective_from": item["effective_from"],
                    "effective_to": item["effective_to"],
                },
            }
        )

    for item in seed.get("exception_of_edges", []):
        all_edges.append(
            {
                "type": "EXCEPTION_OF",
                "source_label": "LegalUnit",
                "source_id": item["source_id"],
                "target_label": "LegalUnit",
                "target_id": item["target_id"],
                "properties": {
                    "effective_from": item["effective_from"],
                    "effective_to": item["effective_to"],
                    "effect": item["effect"],
                },
            }
        )

    # 3. Kiểm định tuyệt đối ZERO DANGLING EDGES
    dangling: list[str] = []
    for idx, edge in enumerate(all_edges):
        sl, sid = edge["source_label"], edge["source_id"]
        tl, tid = edge["target_label"], edge["target_id"]
        if sid not in valid_nodes_by_label.get(sl, set()):
            dangling.append(f"Edge #{idx} ({edge['type']}): missing source {sl}:{sid}")
        if tid not in valid_nodes_by_label.get(tl, set()):
            dangling.append(f"Edge #{idx} ({edge['type']}): missing target {tl}:{tid}")
    if dangling:
        raise ValueError(f"Phát hiện {len(dangling)} cạnh mồ côi:\n" + "\n".join(dangling[:15]))

    # 4. Lưu file JSONL
    nodes_out.parent.mkdir(parents=True, exist_ok=True)
    with nodes_out.open("w", encoding="utf-8") as f:
        for n in ontology_nodes:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")

    with relations_out.open("w", encoding="utf-8") as f:
        for e in all_edges:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    edge_counts = Counter(e["type"] for e in all_edges)
    node_counts = Counter(n["label"] for n in ontology_nodes)
    node_counts["LegalUnit"] = len(units)

    return {
        "nodes": dict(node_counts),
        "edges": dict(edge_counts),
        "total_edges": len(all_edges),
        "dangling_edges": 0,
    }
