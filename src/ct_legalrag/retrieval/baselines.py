"""4 Hệ thống Baseline đối chứng công bằng M1–M4 cho Phase 3 (P3.3–P3.6).

  - M1_naive_rag   : Dense BGE-M3 (Qdrant, top-8), không BM25, không Rerank, không Graph, không Temporal
  - M2_hybrid_rag  : Dense + BM25 (RRF k=60, top-20) -> BGE-Reranker-v2-m3 (top-8)
  - M3_graph_rag   : M2 + Neo4j Static Graph Expansion 1-2 hop (REFERENCES, GUIDES, EXCEPTION_OF) -> Rerank top-8
  - M4_temporal_rag: Trích xuất ngày -> Temporal Filter trên Qdrant + BM25 + Neo4j Graph -> Rerank top-8
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from neo4j import Driver
from qdrant_client import QdrantClient

from ct_legalrag.config import Settings, get_settings, load_experiment_config
from ct_legalrag.evaluation.schemas import (
    ConditionAssessment,
    ExceptionAssessment,
    PredictionRecord,
)
from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient
from ct_legalrag.indexing.build_bm25 import DEFAULT_BM25_PATH, LegalBM25Index
from ct_legalrag.indexing.build_graph import create_driver
from ct_legalrag.indexing.build_vector_index import search_qdrant

PROJECT_ROOT = Path(__file__).resolve().parents[3]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"

VALID_VERDICTS = {"LEGAL", "ILLEGAL", "CONDITIONAL_NEED_INFO", "FACTUAL_EXPLANATION"}

SYSTEM_PROMPT_LEGAL_QA = """Bạn là trợ lý nghiên cứu pháp luật lao động Việt Nam.
Hãy trả lời câu hỏi CHỈ DỰA TRÊN các điều khoản pháp luật được cung cấp trong phần BẰNG CHỨNG.
Trả về ĐÚNG MỘT ĐỐI TƯỢNG JSON hợp lệ (không thêm chữ ngoài JSON) gồm các trường sau:
{
  "predicted_verdict": "LEGAL" | "ILLEGAL" | "CONDITIONAL_NEED_INFO" | "FACTUAL_EXPLANATION",
  "cited_unit_ids": ["danh sách mã unit_id chính xác trích từ [UNIT_ID] trong bằng chứng"],
  "checked_conditions": [
    {"condition_id": "mã hoặc tên ngắn", "description": "mô tả ngắn", "status": "SATISFIED|VIOLATED|MISSING_INFO|NOT_APPLICABLE", "citation": "unit_id hoặc null"}
  ],
  "checked_exceptions": [
    {"exception_id": "mã hoặc tên ngắn", "description": "mô tả ngắn", "status": "TRIGGERED_VIOLATED|TRIGGERED_WAIVED|MISSING_INFO|NOT_APPLICABLE", "citation": "unit_id hoặc null"}
  ],
  "answer_text": "Câu trả lời tiếng Việt súc tích, rõ ràng, nêu rõ kết luận, căn cứ điều khoản, điều kiện bắt buộc và ngoại lệ liên quan."
}
Quy tắc chọn predicted_verdict:
- LEGAL: hành vi/quyết định trong tình huống tuân thủ đủ luật định.
- ILLEGAL: vi phạm ít nhất 1 điều kiện bắt buộc hoặc chạm điều cấm/ngoại lệ.
- CONDITIONAL_NEED_INFO: câu hỏi thiếu dữ kiện quan trọng nên chưa thể kết luận chắc chắn.
- FACTUAL_EXPLANATION: câu hỏi tra cứu quy định, thủ tục, mức hưởng hoặc so sánh 2 mốc thời gian."""


def extract_dates_from_query(
    query: str, default_date: str = "2026-12-10"
) -> tuple[str, str | None]:
    """Trích xuất (event_date, comparison_date) từ câu hỏi tiếng Việt cho M4 Temporal RAG."""
    found: list[str] = []

    # 1. DD/MM/YYYY
    for d, m, y in re.findall(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", query):
        dd, mm, yy = int(d), int(m), int(y)
        if 1 <= mm <= 12 and 1 <= dd <= 31 and 2010 <= yy <= 2030:
            iso = f"{yy:04d}-{mm:02d}-{dd:02d}"
            if iso not in found:
                found.append(iso)

    # 2. tháng MM/YYYY hoặc tháng MM năm YYYY
    for m, y in re.findall(r"tháng\s+(\d{1,2})(?:/|\s+năm\s+)(\d{4})", query, flags=re.I):
        mm, yy = int(m), int(y)
        if 1 <= mm <= 12 and 2010 <= yy <= 2030:
            iso = f"{yy:04d}-{mm:02d}-15"
            if not any(f.startswith(f"{yy:04d}-{mm:02d}-") for f in found):
                found.append(iso)

    # 3. năm YYYY (khi không có tháng/ngày đi kèm năm đó)
    for y in re.findall(r"năm\s+(\d{4})\b", query, flags=re.I):
        yy = int(y)
        if 2012 <= yy <= 2030 and not any(f.startswith(f"{yy:04d}-") for f in found):
            found.append(f"{yy:04d}-06-15")

    if not found:
        return default_date, None
    if len(found) == 1:
        return found[0], None
    # Nếu có >= 2 mốc và là câu so sánh -> chọn mốc mới nhất làm event_date, mốc cũ hơn làm comparison_date
    found_sorted = sorted(found)
    return found_sorted[-1], found_sorted[0]


def reciprocal_rank_fusion(
    ranked_lists: list[list[dict[str, Any]]],
    k: int = 60,
    top_n: int = 20,
) -> list[dict[str, Any]]:
    """Hợp nhất danh sách xếp hạng Dense + Sparse bằng RRF (k=60)."""
    scores: dict[str, float] = {}
    items: dict[str, dict[str, Any]] = {}
    for lst in ranked_lists:
        for rank, doc in enumerate(lst, start=1):
            uid = doc["unit_id"]
            scores[uid] = scores.get(uid, 0.0) + 1.0 / (k + rank)
            if uid not in items:
                items[uid] = dict(doc)

    merged_ids = sorted(scores.keys(), key=lambda u: scores[u], reverse=True)[:top_n]
    out: list[dict[str, Any]] = []
    for rank, uid in enumerate(merged_ids, start=1):
        d = dict(items[uid])
        d["rrf_score"] = scores[uid]
        d["rank"] = rank
        out.append(d)
    return out


def expand_graph_neighbors(
    driver: Driver,
    seed_unit_ids: list[str],
    *,
    database: str = "neo4j",
    event_date: str | None = None,
    max_neighbors: int = 12,
) -> list[dict[str, Any]]:
    """Mở rộng 1-2 hop trên Neo4j theo REFERENCES / GUIDES / EXCEPTION_OF / AMENDS / REPLACES."""
    if not seed_unit_ids:
        return []

    temporal_clause = (
        "WHERE n.effective_from <= $event_date "
        "AND (n.effective_to IS NULL OR n.effective_to >= $event_date)"
        if event_date
        else ""
    )
    cypher = f"""
    MATCH (s:LegalUnit)
    WHERE s.unit_id IN $seed_ids
    MATCH (s)-[r:REFERENCES|GUIDES|EXCEPTION_OF|AMENDS|REPLACES*1..2]-(n:LegalUnit)
    {temporal_clause}
    WITH DISTINCT n
    WHERE NOT n.unit_id IN $seed_ids
    RETURN n.unit_id AS unit_id, n.doc_code AS doc_code, n.version_tag AS version_tag,
           n.hierarchy_level AS hierarchy_level, n.article_number AS article_number,
           n.effective_from AS effective_from, n.effective_to AS effective_to,
           n.status AS status, n.context_header AS context_header, n.text AS text
    LIMIT $limit
    """
    with driver.session(database=database) as session:
        rows = session.run(
            cypher,
            seed_ids=seed_unit_ids,
            event_date=event_date,
            limit=max_neighbors,
        )
        return [dict(r) for r in rows]


def _format_evidence_block(passages: list[dict[str, Any]]) -> str:
    blocks = []
    for i, p in enumerate(passages, start=1):
        eff_to = p.get("effective_to") or "hiện tại"
        header = p.get("context_header") or ""
        blocks.append(
            f"[{i}] UNIT_ID: {p['unit_id']} | Hiệu lực: {p.get('effective_from')} -> {eff_to}\n"
            f"Ngữ cảnh: {header}\n"
            f"Nội dung: {p.get('text', '')[:1200]}"
        )
    return "\n\n".join(blocks)


class BaselineRAGSystem:
    """Khung thực thi thống nhất cho 4 baseline M1–M4 theo cờ trong `configs/experiment.yaml`."""

    def __init__(
        self,
        system_name: str,
        *,
        settings: Settings | None = None,
    ) -> None:
        self.system_name = system_name
        self.settings = settings or get_settings()
        exp_cfg = load_experiment_config()
        self.sys_cfg = exp_cfg["systems"][system_name]
        self.ret_cfg = exp_cfg["retrieval"]
        self.default_ref_date = exp_cfg["experiment"]["default_reference_date"]

        self.ai = UnifiedKaggleAIClient(self.settings)
        self.qdrant = QdrantClient(
            url=self.settings.qdrant_url, api_key=self.settings.qdrant_api_key or None
        )
        self.bm25 = LegalBM25Index.load(DEFAULT_BM25_PATH) if self.sys_cfg["use_bm25"] else None
        self.neo4j_driver = create_driver(self.settings) if self.sys_cfg["use_graph"] else None
        self.unit_ids_valid = {
            json.loads(ln)["unit_id"]
            for ln in UNITS_PATH.read_text(encoding="utf-8").splitlines()
            if ln.strip()
        }

    def close(self) -> None:
        if self.neo4j_driver is not None:
            self.neo4j_driver.close()

    def _retrieve_for_date(self, query: str, q_vec: list[float], event_date: str | None) -> list[dict[str, Any]]:
        dense_k = self.ret_cfg["dense_top_k"] if self.sys_cfg["use_bm25"] else self.ret_cfg["final_top_k"]
        dense_hits = search_qdrant(
            q_vec,
            top_k=dense_k,
            event_date=event_date,
            client=self.qdrant,
            settings=self.settings,
        )

        if not self.sys_cfg["use_bm25"]:
            return dense_hits[: self.ret_cfg["final_top_k"]]

        assert self.bm25 is not None
        bm25_hits = self.bm25.search(
            query, top_k=self.ret_cfg["bm25_top_k"], event_date=event_date
        )
        candidates = reciprocal_rank_fusion(
            [dense_hits, bm25_hits], k=self.ret_cfg["rrf_k"], top_n=20
        )

        if self.sys_cfg["use_graph"] and self.neo4j_driver is not None:
            seed_ids = [c["unit_id"] for c in candidates[:6]]
            neighbors = expand_graph_neighbors(
                self.neo4j_driver,
                seed_ids,
                database=self.settings.neo4j_database,
                event_date=event_date,
                max_neighbors=10,
            )
            seen = {c["unit_id"] for c in candidates}
            for nb in neighbors:
                if nb["unit_id"] not in seen:
                    candidates.append(nb)
                    seen.add(nb["unit_id"])

        if self.sys_cfg["use_reranker"]:
            return self.ai.rerank(query, candidates, top_n=self.ret_cfg["final_top_k"])
        return candidates[: self.ret_cfg["final_top_k"]]

    def predict(self, item: dict[str, Any]) -> PredictionRecord:
        t0 = time.perf_counter()
        query = item["query"]
        q_vec = self.ai.embed_query(query)

        detected_date: str | None = None
        if self.sys_cfg["use_temporal_filter"]:
            ev_date, cmp_date = extract_dates_from_query(query, self.default_ref_date)
            detected_date = ev_date
            if cmp_date:
                # Lát cắt song song 2 mốc thời gian cho câu so sánh
                hits_new = self._retrieve_for_date(query, q_vec, ev_date)
                hits_old = self._retrieve_for_date(query, q_vec, cmp_date)
                seen: set[str] = set()
                passages: list[dict[str, Any]] = []
                for p in hits_new[:5] + hits_old[:5]:
                    if p["unit_id"] not in seen:
                        passages.append(p)
                        seen.add(p["unit_id"])
            else:
                passages = self._retrieve_for_date(query, q_vec, ev_date)
        else:
            passages = self._retrieve_for_date(query, q_vec, None)

        retrieved_ids = [p["unit_id"] for p in passages]
        evidence_str = _format_evidence_block(passages)
        user_prompt = (
            f"CÂU HỎI NGƯỜI DÙNG:\n{query}\n\n"
            f"BẰNG CHỨNG PHÁP LUẬT ĐƯỢC TRUY XUẤT:\n{evidence_str}\n\n"
            "Hãy phân tích kỹ và trả về JSON theo đúng định dạng yêu cầu."
        )

        res = self.ai.chat_json(
            SYSTEM_PROMPT_LEGAL_QA, user_prompt
        )
        parsed = res["parsed"]
        raw_text = res["raw_text"]
        p_tok = res["prompt_tokens"]
        c_tok = res["completion_tokens"]
        verdict = parsed.get("predicted_verdict", "FACTUAL_EXPLANATION")
        if verdict not in VALID_VERDICTS:
            verdict = "FACTUAL_EXPLANATION"

        raw_cits = parsed.get("cited_unit_ids") or []
        cited_ids = [str(c).strip() for c in raw_cits if isinstance(c, str) and c.strip()]

        def _parse_conds(raw_list: Any) -> list[ConditionAssessment]:
            out: list[ConditionAssessment] = []
            if not isinstance(raw_list, list):
                return out
            for x in raw_list:
                if isinstance(x, dict):
                    st = x.get("status", "NOT_APPLICABLE")
                    if st not in {"SATISFIED", "VIOLATED", "MISSING_INFO", "NOT_APPLICABLE"}:
                        st = "NOT_APPLICABLE"
                    out.append(
                        ConditionAssessment(
                            condition_id=str(x.get("condition_id", "")),
                            description=str(x.get("description", "")),
                            status=st,
                            citation=x.get("citation"),
                        )
                    )
            return out

        def _parse_excs(raw_list: Any) -> list[ExceptionAssessment]:
            out: list[ExceptionAssessment] = []
            if not isinstance(raw_list, list):
                return out
            for x in raw_list:
                if isinstance(x, dict):
                    st = x.get("status", "NOT_APPLICABLE")
                    if st not in {
                        "TRIGGERED_VIOLATED",
                        "TRIGGERED_WAIVED",
                        "MISSING_INFO",
                        "NOT_APPLICABLE",
                    }:
                        st = "NOT_APPLICABLE"
                    out.append(
                        ExceptionAssessment(
                            exception_id=str(x.get("exception_id", "")),
                            description=str(x.get("description", "")),
                            status=st,
                            citation=x.get("citation"),
                        )
                    )
            return out

        return PredictionRecord(
            id=item["id"],
            system_name=self.system_name,
            predicted_verdict=verdict,
            retrieved_unit_ids=retrieved_ids,
            cited_unit_ids=cited_ids,
            checked_conditions=_parse_conds(parsed.get("checked_conditions")),
            checked_exceptions=_parse_excs(parsed.get("checked_exceptions")),
            answer_text=str(parsed.get("answer_text") or raw_text),
            detected_event_date=detected_date,
            latency_sec=round(time.perf_counter() - t0, 4),
            prompt_tokens=p_tok,
            completion_tokens=c_tok,
        )
