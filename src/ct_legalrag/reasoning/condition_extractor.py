"""Module 2: Legal Condition Extraction & Decomposition — Đóng góp C1 (Phase 4 — P4.2).

Hỗ trợ 2 chiến lược để so sánh thực nghiệm trên `dev.jsonl` và chạy Ablation Study ở Phase 5:
  1. `graph_guided` (Chính — C1): Truy vấn tri thức Ontology (`:LegalEvent` -> `:LegalCondition`
     & `:LegalException` -> `governed_by` `:LegalUnit`) lọc theo hiệu lực `event_date` (và
     `comparison_date` nếu là câu so sánh), sinh danh sách điều kiện bắt buộc, ngoại lệ ẩn và
     các truy vấn con (Sub-queries) có căn cứ điều luật cụ thể.
  2. `prompt_only` (Đối chứng P4.2): Yêu cầu Qwen3-4B tự phân rã điều kiện & ngoại lệ không dùng
     đồ thị Ontology.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

import yaml
from neo4j import Driver
from pydantic import BaseModel, Field

from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient, extract_json_object
from ct_legalrag.reasoning.query_understanding import QueryAnalysis

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY_SEED_PATH = PROJECT_ROOT / "data" / "processed" / "legal_ontology_seed.yaml"
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"


class DecomposedCondition(BaseModel):
    condition_id: str
    name_vi: str
    category: str = "general"
    is_mandatory: bool = True
    description: str = ""
    governed_unit_ids: list[str] = Field(default_factory=list)
    priority: int = 1


class DecomposedException(BaseModel):
    exception_id: str
    name_vi: str
    effect: str = "prohibits_termination"
    protected_group: str = "none"
    description: str = ""
    governed_unit_ids: list[str] = Field(default_factory=list)
    priority: int = 1


class SubQuery(BaseModel):
    target_id: str
    target_type: Literal["condition", "exception", "amendment"]
    query_text: str
    target_date: str
    seed_unit_ids: list[str] = Field(default_factory=list)


class DecompositionPlan(BaseModel):
    strategy: Literal["graph_guided", "prompt_only"] = "graph_guided"
    legal_events: list[str] = Field(default_factory=list)
    required_conditions: list[DecomposedCondition] = Field(default_factory=list)
    potential_exceptions: list[DecomposedException] = Field(default_factory=list)
    sub_queries: list[SubQuery] = Field(default_factory=list)
    graph_seed_unit_ids: list[str] = Field(default_factory=list)


def _is_unit_valid_at(unit: dict[str, Any], date_str: str) -> bool:
    eff_from = unit.get("effective_from") or "0000-01-01"
    eff_to = unit.get("effective_to")
    return eff_from <= date_str and (eff_to is None or eff_to >= date_str)


class OntologyKnowledgeBase:
    """Nạp Ontology 9 LegalEvent / 22 LegalCondition / 12 LegalException từ YAML (khớp 100% Neo4j).

    Cho phép Module 2 chạy thống nhất cả khi có Neo4j local lẫn khi chạy batch trên Kaggle GPU.
    """

    def __init__(
        self,
        ontology_path: Path = ONTOLOGY_SEED_PATH,
        units_path: Path = UNITS_PATH,
    ) -> None:
        raw = yaml.safe_load(ontology_path.read_text(encoding="utf-8"))
        self.events: dict[str, dict[str, Any]] = {e["event_id"]: e for e in raw.get("events", [])}
        self.conditions: dict[str, dict[str, Any]] = {
            c["condition_id"]: c for c in raw.get("conditions", [])
        }
        self.exceptions: dict[str, dict[str, Any]] = {
            e["exception_id"]: e for e in raw.get("exceptions", [])
        }
        self.amends_edges: list[dict[str, Any]] = raw.get("amends_edges", [])
        self.replaces_edges: list[dict[str, Any]] = raw.get("replaces_edges", [])
        self.unit_map: dict[str, dict[str, Any]] = {
            row["unit_id"]: row
            for row in (
                json.loads(ln)
                for ln in units_path.read_text(encoding="utf-8").splitlines()
                if ln.strip()
            )
        }

    def filter_valid_units(
        self,
        unit_ids: list[str],
        dates: list[str],
    ) -> list[str]:
        """Lọc các `governed_by` unit_id còn hiệu lực tại ít nhất 1 mốc trong `dates`."""
        valid: list[str] = []
        for uid in unit_ids:
            u = self.unit_map.get(uid)
            if u is None:
                continue
            if any(_is_unit_valid_at(u, dt) for dt in dates):
                valid.append(uid)
        return valid

    def query_neo4j_event_ontology(
        self,
        driver: Driver,
        event_ids: list[str],
        *,
        database: str = "neo4j",
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Truy vấn trực tiếp Neo4j `:LegalEvent` -> `:LegalCondition` & `:LegalException`."""
        cypher_cond = """
        MATCH (ev:LegalEvent)-[r:REQUIRES_CONDITION]->(c:LegalCondition)
        WHERE ev.event_id IN $event_ids
        OPTIONAL MATCH (c)-[:GOVERNED_BY]->(u:LegalUnit)
        RETURN c.condition_id AS condition_id, c.name_vi AS name_vi,
               c.category AS category, c.is_mandatory AS is_mandatory,
               c.description AS description, min(r.priority) AS priority,
               collect(DISTINCT u.unit_id) AS governed_by
        ORDER BY priority ASC
        """
        cypher_exc = """
        MATCH (ev:LegalEvent)-[r:HAS_EXCEPTION]->(e:LegalException)
        WHERE ev.event_id IN $event_ids
        OPTIONAL MATCH (e)-[:GOVERNED_BY]->(u:LegalUnit)
        RETURN e.exception_id AS exception_id, e.name_vi AS name_vi,
               e.effect AS effect, e.protected_group AS protected_group,
               e.description AS description, min(r.priority) AS priority,
               collect(DISTINCT u.unit_id) AS governed_by
        ORDER BY priority ASC
        """
        with driver.session(database=database) as session:
            conds = [dict(r) for r in session.run(cypher_cond, event_ids=event_ids)]
            excs = [dict(r) for r in session.run(cypher_exc, event_ids=event_ids)]
        return conds, excs

    def get_event_conditions_and_exceptions(
        self,
        event_ids: list[str],
        dates: list[str],
        *,
        neo4j_driver: Driver | None = None,
        database: str = "neo4j",
    ) -> tuple[list[DecomposedCondition], list[DecomposedException]]:
        cond_records: dict[str, DecomposedCondition] = {}
        exc_records: dict[str, DecomposedException] = {}

        if neo4j_driver is not None:
            try:
                raw_conds, raw_excs = self.query_neo4j_event_ontology(
                    neo4j_driver, event_ids, database=database
                )
                for row in raw_conds:
                    cid = row["condition_id"]
                    valid_u = self.filter_valid_units(row.get("governed_by") or [], dates)
                    cond_records[cid] = DecomposedCondition(
                        condition_id=cid,
                        name_vi=row.get("name_vi") or cid,
                        category=row.get("category") or "general",
                        is_mandatory=bool(row.get("is_mandatory", True)),
                        description=row.get("description") or "",
                        governed_unit_ids=valid_u,
                        priority=int(row.get("priority") or 1),
                    )
                for row in raw_excs:
                    eid = row["exception_id"]
                    valid_u = self.filter_valid_units(row.get("governed_by") or [], dates)
                    exc_records[eid] = DecomposedException(
                        exception_id=eid,
                        name_vi=row.get("name_vi") or eid,
                        effect=row.get("effect") or "prohibits_termination",
                        protected_group=row.get("protected_group") or "none",
                        description=row.get("description") or "",
                        governed_unit_ids=valid_u,
                        priority=int(row.get("priority") or 1),
                    )
            except Exception:
                cond_records.clear()
                exc_records.clear()

        # Fallback / offline mirror 100% đồng nhất từ Ontology YAML
        if not cond_records and not exc_records:
            for ev_id in event_ids:
                ev = self.events.get(ev_id)
                if not ev:
                    continue
                for cref in ev.get("conditions", []):
                    cid = cref["condition_id"]
                    cobj = self.conditions.get(cid)
                    if not cobj or cid in cond_records:
                        continue
                    valid_u = self.filter_valid_units(cobj.get("governed_by", []), dates)
                    cond_records[cid] = DecomposedCondition(
                        condition_id=cid,
                        name_vi=cobj["name_vi"],
                        category=cobj.get("category", "general"),
                        is_mandatory=bool(cref.get("is_mandatory", cobj.get("is_mandatory", True))),
                        description=cobj.get("description", ""),
                        governed_unit_ids=valid_u,
                        priority=int(cref.get("priority", 1)),
                    )
                for eref in ev.get("exceptions", []):
                    eid = eref["exception_id"]
                    eobj = self.exceptions.get(eid)
                    if not eobj or eid in exc_records:
                        continue
                    valid_u = self.filter_valid_units(eobj.get("governed_by", []), dates)
                    exc_records[eid] = DecomposedException(
                        exception_id=eid,
                        name_vi=eobj["name_vi"],
                        effect=eobj.get("effect", "prohibits_termination"),
                        protected_group=eobj.get("protected_group", "none"),
                        description=eobj.get("description", ""),
                        governed_unit_ids=valid_u,
                        priority=int(eref.get("priority", 1)),
                    )

        conds = sorted(cond_records.values(), key=lambda c: c.priority)
        excs = sorted(exc_records.values(), key=lambda e: e.priority)
        return conds, excs


SYSTEM_PROMPT_DECOMPOSE_ONLY = """Bạn là chuyên gia phân tích điều kiện pháp luật lao động Việt Nam.
Từ câu hỏi tình huống, hãy phân rã thành các điều kiện bắt buộc và ngoại lệ cần kiểm tra, trả về DUY NHẤT 1 JSON:
{
  "required_conditions": [{"condition_id": "C1", "name_vi": "...", "description": "..."}],
  "potential_exceptions": [{"exception_id": "E1", "name_vi": "...", "effect": "prohibits_termination|waives_notice|modifies_rule", "description": "..."}],
  "sub_queries": ["truy vấn con 1", "truy vấn con 2"]
}"""


class ConditionExtractor:
    """Module 2 (Đóng góp C1): Phân rã tình huống thành Điều kiện bắt buộc + Ngoại lệ + Sub-queries."""

    def __init__(
        self,
        ontology_kb: OntologyKnowledgeBase | None = None,
        *,
        neo4j_driver: Driver | None = None,
        neo4j_database: str = "neo4j",
        llm_client: UnifiedKaggleAIClient | None = None,
        strategy: Literal["graph_guided", "prompt_only"] = "graph_guided",
    ) -> None:
        self.ontology_kb = ontology_kb or OntologyKnowledgeBase()
        self.neo4j_driver = neo4j_driver
        self.neo4j_database = neo4j_database
        self.llm_client = llm_client
        self.strategy = strategy

    def decompose(self, query: str, analysis: QueryAnalysis) -> DecompositionPlan:
        if self.strategy == "prompt_only":
            return self._decompose_prompt_only(query, analysis)
        return self._decompose_graph_guided(query, analysis)

    def _decompose_graph_guided(self, query: str, analysis: QueryAnalysis) -> DecompositionPlan:
        dates = [analysis.event_date]
        if analysis.comparison_date:
            dates.append(analysis.comparison_date)

        conds, excs = self.ontology_kb.get_event_conditions_and_exceptions(
            analysis.legal_events,
            dates,
            neo4j_driver=self.neo4j_driver,
            database=self.neo4j_database,
        )

        # Đảm bảo bổ sung ngoại lệ đặc thù nếu câu hỏi nhắc rõ (VD: thai sản, công đoàn, nghề đặc thù)
        existing_eids = {e.exception_id for e in excs}
        topic_to_exc = {
            "maternity_art139": "E_MATERNITY_AND_CHILD_UNDER_12M",
            "special_occupation_art7_nd145": "E_SPECIAL_OCCUPATION_NOTICE",
            "union_leader_art177": "E_UNION_REPRESENTATIVE_PROTECTION",
        }
        for topic in analysis.mentioned_special_topics:
            eid = topic_to_exc.get(topic)
            if eid and eid not in existing_eids and eid in self.ontology_kb.exceptions:
                eobj = self.ontology_kb.exceptions[eid]
                excs.append(
                    DecomposedException(
                        exception_id=eid,
                        name_vi=eobj["name_vi"],
                        effect=eobj.get("effect", "prohibits_termination"),
                        protected_group=eobj.get("protected_group", "none"),
                        description=eobj.get("description", ""),
                        governed_unit_ids=self.ontology_kb.filter_valid_units(
                            eobj.get("governed_by", []), dates
                        ),
                        priority=0,
                    )
                )
                existing_eids.add(eid)

        sub_queries: list[SubQuery] = []
        seed_uids: list[str] = []

        for c in conds:
            seed_uids.extend(c.governed_unit_ids)
            for dt in dates:
                dt_valid = self.ontology_kb.filter_valid_units(c.governed_unit_ids, [dt])
                sub_queries.append(
                    SubQuery(
                        target_id=c.condition_id,
                        target_type="condition",
                        query_text=f"{c.name_vi}. {c.description[:180]}",
                        target_date=dt,
                        seed_unit_ids=dt_valid,
                    )
                )

        # Ưu tiên tối đa 4 ngoại lệ quan trọng nhất (những ngoại lệ có ngữ cảnh khớp hoặc priority cao)
        q_low = query.lower()
        scored_excs = sorted(
            excs,
            key=lambda e: (
                -int(
                    any(
                        tok in q_low
                        for tok in e.name_vi.lower().split()
                        if len(tok) >= 4
                    )
                ),
                e.priority,
            ),
        )
        for e in scored_excs[:4]:
            seed_uids.extend(e.governed_unit_ids)
            for dt in dates:
                dt_valid = self.ontology_kb.filter_valid_units(e.governed_unit_ids, [dt])
                sub_queries.append(
                    SubQuery(
                        target_id=e.exception_id,
                        target_type="exception",
                        query_text=f"{e.name_vi}. {e.description[:180]}",
                        target_date=dt,
                        seed_unit_ids=dt_valid,
                    )
                )

        # Bổ sung điều khoản sửa đổi 2026 nếu thuộc 3 nhóm sửa đổi BLLĐ hợp nhất 18/VBHN-VPQH
        amend_topic_map = {
            "maternity_art139": [
                "45-2019-QH14:v2021:Art139:Cl1",
                "45-2019-QH14:v2026-07:Art139:Cl1",
                "45-2019-QH14:v2021:Art139",
                "45-2019-QH14:v2026-07:Art139",
            ],
            "vocational_art59_61": [
                "45-2019-QH14:v2021:Art59:Cl2:Pta",
                "45-2019-QH14:v2026-01:Art59:Cl2:Pta",
                "45-2019-QH14:v2021:Art61:Cl3",
                "45-2019-QH14:v2026-01:Art61:Cl3",
            ],
            "foreign_worker_art154": [
                "45-2019-QH14:v2021:Art154",
                "45-2019-QH14:v2026-01:Art154",
                "45-2019-QH14:v2026-01:Art154:Cl8a",
            ],
        }
        for topic in analysis.mentioned_special_topics:
            cand_uids = amend_topic_map.get(topic, [])
            if not cand_uids:
                continue
            valid_amend = self.ontology_kb.filter_valid_units(cand_uids, dates)
            seed_uids.extend(valid_amend)
            for dt in dates:
                dt_valid = self.ontology_kb.filter_valid_units(cand_uids, [dt])
                if dt_valid:
                    sub_queries.append(
                        SubQuery(
                            target_id=f"AMEND_{topic}",
                            target_type="amendment",
                            query_text=query[:220],
                            target_date=dt,
                            seed_unit_ids=dt_valid,
                        )
                    )

        return DecompositionPlan(
            strategy="graph_guided",
            legal_events=analysis.legal_events,
            required_conditions=conds,
            potential_exceptions=excs,
            sub_queries=sub_queries,
            graph_seed_unit_ids=list(dict.fromkeys(seed_uids)),
        )

    def _decompose_prompt_only(self, query: str, analysis: QueryAnalysis) -> DecompositionPlan:
        """Chiến lược đối chứng P4.2: chỉ dùng prompt LLM (không dùng Ontology Graph)."""
        conds: list[DecomposedCondition] = []
        excs: list[DecomposedException] = []
        sub_queries: list[SubQuery] = []

        if self.llm_client is not None:
            res = self.llm_client.chat_json(
                SYSTEM_PROMPT_DECOMPOSE_ONLY,
                f"Câu hỏi: {query}\nNgày sự việc: {analysis.event_date}",
                max_tokens=512,
                temperature=0.0,
                seed=42,
            )
            parsed = res.get("parsed") or extract_json_object(res.get("raw_text", ""))
            for i, c in enumerate(parsed.get("required_conditions") or [], start=1):
                if isinstance(c, dict):
                    conds.append(
                        DecomposedCondition(
                            condition_id=str(c.get("condition_id") or f"C_PROMPT_{i}"),
                            name_vi=str(c.get("name_vi") or ""),
                            description=str(c.get("description") or ""),
                            priority=i,
                        )
                    )
            for i, e in enumerate(parsed.get("potential_exceptions") or [], start=1):
                if isinstance(e, dict):
                    excs.append(
                        DecomposedException(
                            exception_id=str(e.get("exception_id") or f"E_PROMPT_{i}"),
                            name_vi=str(e.get("name_vi") or ""),
                            effect=str(e.get("effect") or "prohibits_termination"),
                            description=str(e.get("description") or ""),
                            priority=i,
                        )
                    )
            for i, sq in enumerate(parsed.get("sub_queries") or [], start=1):
                if isinstance(sq, str) and sq.strip():
                    sub_queries.append(
                        SubQuery(
                            target_id=f"SQ_{i}",
                            target_type="condition",
                            query_text=sq.strip(),
                            target_date=analysis.event_date,
                        )
                    )
        else:
            # Offline fallback cho prompt_only (không gắn seed_unit_ids từ Ontology)
            conds.append(
                DecomposedCondition(
                    condition_id="C_PROMPT_GENERAL",
                    name_vi="Điều kiện pháp lý chung theo câu hỏi",
                    description=query[:200],
                    priority=1,
                )
            )
            sub_queries.append(
                SubQuery(
                    target_id="C_PROMPT_GENERAL",
                    target_type="condition",
                    query_text=query[:220],
                    target_date=analysis.event_date,
                )
            )

        return DecompositionPlan(
            strategy="prompt_only",
            legal_events=analysis.legal_events,
            required_conditions=conds,
            potential_exceptions=excs,
            sub_queries=sub_queries,
            graph_seed_unit_ids=[],
        )
