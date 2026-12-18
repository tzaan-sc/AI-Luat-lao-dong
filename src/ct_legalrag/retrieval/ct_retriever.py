"""Module 3: Hybrid Temporal Graph Retrieval — Đóng góp C2 (Phase 4 — P4.3).

Kết hợp đồng bộ 4 tầng truy xuất có nhận thức thời gian & điều kiện:
  1. Main-query Hybrid Search: Dense (`Qdrant` BGE-M3 hoặc NumPy in-memory) + Sparse (`BM25` pháp lý)
     có gắn Temporal Filter tại `event_date` (và song song lát cắt `comparison_date` cho Q6_compare).
  2. Condition/Exception Sub-query & Ontology Seed Retrieval (cộng hưởng C1 → C2): truy vấn riêng
     từng điều kiện & ngoại lệ ẩn và nạp trực tiếp các `:LegalUnit` hợp lệ từ Ontology `GOVERNED_BY`.
  3. Temporal-aware 1–2 Hop Graph Expansion: mở rộng `GUIDES`, `REFERENCES`, `EXCEPTION_OF`,
     `AMENDS`, `REPLACES` hợp lệ tại mốc ngày truy vấn (nối cặp cũ–mới trên `AMENDS`/`REPLACES` khi so sánh).
  4. Cross-Encoder Reranking (`BGE-Reranker-v2-m3`) kèm bảo lưu slot cho điều kiện & ngoại lệ ẩn,
     và cung cấp `retrieve_for_missing_requirement(...)` cho Corrective Loop ở Module 4.
"""

from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable

import numpy as np
from neo4j import Driver
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient

from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient
from ct_legalrag.indexing.build_bm25 import DEFAULT_BM25_PATH, LegalBM25Index, date_to_int
from ct_legalrag.indexing.build_vector_index import search_qdrant
from ct_legalrag.reasoning.condition_extractor import DecompositionPlan
from ct_legalrag.reasoning.query_understanding import QueryAnalysis
from ct_legalrag.retrieval.baselines import expand_graph_neighbors, reciprocal_rank_fusion

PROJECT_ROOT = Path(__file__).resolve().parents[3]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
RELS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_relations.jsonl"

GRAPH_REL_TYPES = {"REFERENCES", "GUIDES", "EXCEPTION_OF", "AMENDS", "REPLACES"}
TEMPORAL_LINK_TYPES = {"AMENDS", "REPLACES"}


class RetrievedEvidenceBundle(BaseModel):
    """Tập bằng chứng truy xuất có gắn nhãn điều kiện/ngoại lệ phục vụ Module 4 & 5."""

    passages: list[dict[str, Any]] = Field(default_factory=list)
    evidence_by_target: dict[str, list[str]] = Field(default_factory=dict)
    dates_queried: list[str] = Field(default_factory=list)
    retrieval_sec: float = 0.0


def _load_unit_map(units_path: Path = UNITS_PATH) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    units = [
        json.loads(ln)
        for ln in units_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    return units, {u["unit_id"]: u for u in units}


def _load_local_graph(
    rels_path: Path = RELS_PATH,
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Xây đồ thị kề (undirected) khớp 100% Neo4j Cypher cho chạy batch Kaggle & test offline."""
    adj_all: dict[str, set[str]] = defaultdict(set)
    adj_temporal: dict[str, set[str]] = defaultdict(set)
    for ln in rels_path.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        r = json.loads(ln)
        if r["source_label"] != "LegalUnit" or r["target_label"] != "LegalUnit":
            continue
        rtype = r["type"]
        s, t = r["source_id"], r["target_id"]
        if rtype in GRAPH_REL_TYPES:
            adj_all[s].add(t)
            adj_all[t].add(s)
        if rtype in TEMPORAL_LINK_TYPES:
            adj_temporal[s].add(t)
            adj_temporal[t].add(s)
    return adj_all, adj_temporal


def _unit_valid_at(unit: dict[str, Any], dt: str | None) -> bool:
    if dt is None:
        return True
    ef = unit.get("effective_from") or "0000-01-01"
    et = unit.get("effective_to")
    return ef <= dt and (et is None or et >= dt)


class CTTemporalGraphRetriever:
    """Module 3 (Đóng góp C2): Hybrid Temporal Graph Retriever có nhận thức điều kiện & ngoại lệ."""

    def __init__(
        self,
        *,
        bm25_index: LegalBM25Index | None = None,
        qdrant_client: QdrantClient | None = None,
        qdrant_collection: str = "vn_labor_law_termination",
        neo4j_driver: Driver | None = None,
        neo4j_database: str = "neo4j",
        ai_client: UnifiedKaggleAIClient | None = None,
        # Tùy chọn backend in-memory (NumPy + adjacency) cho Kaggle batch & dev component eval
        corpus_vecs: np.ndarray | None = None,
        semantic_search_fn: Callable[[str, int, str | None], list[dict[str, Any]]] | None = None,
        rerank_fn: Callable[[str, list[dict[str, Any]], int], list[dict[str, Any]]] | None = None,
        units_path: Path = UNITS_PATH,
        rels_path: Path = RELS_PATH,
        dense_top_k: int = 20,
        bm25_top_k: int = 20,
        rrf_k: int = 60,
        final_top_k: int = 10,
        enable_temporal_filter: bool = True,
        enable_graph_expansion: bool = True,
        enable_condition_decomposition: bool = True,
    ) -> None:
        self.units, self.unit_map = _load_unit_map(units_path)
        self.unit_eff_from = np.array(
            [date_to_int(u["effective_from"], 0) for u in self.units], dtype=np.int32
        )
        self.unit_eff_to = np.array(
            [date_to_int(u["effective_to"], 99991231) for u in self.units], dtype=np.int32
        )
        self.adj_all, self.adj_temporal = _load_local_graph(rels_path)

        if bm25_index is not None:
            self.bm25 = bm25_index
        elif DEFAULT_BM25_PATH.exists():
            self.bm25 = LegalBM25Index.load(DEFAULT_BM25_PATH)
        else:
            self.bm25 = LegalBM25Index.build_from_jsonl(units_path)

        self.qdrant = qdrant_client
        self.qdrant_collection = qdrant_collection
        self.neo4j_driver = neo4j_driver
        self.neo4j_database = neo4j_database
        self.ai_client = ai_client
        self.corpus_vecs = corpus_vecs
        self.semantic_search_fn = semantic_search_fn
        self.rerank_fn = rerank_fn

        self.dense_top_k = dense_top_k
        self.bm25_top_k = bm25_top_k
        self.rrf_k = rrf_k
        self.final_top_k = final_top_k
        self.enable_temporal_filter = enable_temporal_filter
        self.enable_graph_expansion = enable_graph_expansion
        self.enable_condition_decomposition = enable_condition_decomposition

    # ------------------------------------------------------------------
    # Các phép truy xuất cơ sở (Dense / BM25 / Graph / Rerank)
    # ------------------------------------------------------------------

    def _dense_search(
        self,
        query: str,
        *,
        top_k: int,
        event_date: str | None,
        query_vec: np.ndarray | list[float] | None = None,
    ) -> list[dict[str, Any]]:
        if self.corpus_vecs is not None and query_vec is not None:
            qv = np.asarray(query_vec, dtype=np.float32)
            scores = self.corpus_vecs @ qv
            if event_date is not None:
                t_int = date_to_int(event_date)
                mask = (self.unit_eff_from <= t_int) & (self.unit_eff_to >= t_int)
                scores = np.where(mask, scores, -1e9)
            k = min(top_k, len(self.units))
            top_idx = np.argpartition(scores, -k)[-k:]
            top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]
            out: list[dict[str, Any]] = []
            for rank, idx in enumerate(top_idx, start=1):
                if scores[idx] <= -1e8:
                    continue
                d = dict(self.units[int(idx)])
                d["score"] = float(scores[idx])
                d["rank"] = rank
                out.append(d)
            return out

        if self.semantic_search_fn is not None:
            try:
                return self.semantic_search_fn(query, top_k, event_date)
            except Exception:
                return []

        if self.qdrant is not None:
            vec = (
                list(query_vec)
                if query_vec is not None
                else (self.ai_client.embed([query])[0] if self.ai_client is not None else None)
            )
            if vec is not None:
                return search_qdrant(
                    self.qdrant,
                    vec,
                    collection_name=self.qdrant_collection,
                    top_k=top_k,
                    event_date=event_date,
                )
        return []

    def _expand_graph(
        self,
        seed_ids: list[str],
        *,
        event_date: str | None,
        max_neighbors: int = 12,
        include_temporal_pairs: bool = False,
    ) -> list[dict[str, Any]]:
        if not seed_ids:
            return []

        if self.neo4j_driver is not None and not include_temporal_pairs:
            try:
                return expand_graph_neighbors(
                    self.neo4j_driver,
                    seed_ids,
                    database=self.neo4j_database,
                    event_date=event_date,
                    max_neighbors=max_neighbors,
                )
            except Exception:
                pass

        # Local adjacency expansion (100% tương đương Neo4j Cypher)
        found: list[dict[str, Any]] = []
        seen = set(seed_ids)
        frontier = list(seed_ids)

        if include_temporal_pairs:
            for u in seed_ids:
                for nb in sorted(self.adj_temporal.get(u, ())):
                    if nb in seen:
                        continue
                    nb_u = self.unit_map.get(nb)
                    if nb_u is not None:
                        seen.add(nb)
                        found.append(dict(nb_u))
                        if len(found) >= max_neighbors:
                            return found

        for _hop in range(2):
            nxt: list[str] = []
            for u in frontier:
                for nb in sorted(self.adj_all.get(u, ())):
                    if nb in seen:
                        continue
                    nb_u = self.unit_map.get(nb)
                    if nb_u is None or not _unit_valid_at(nb_u, event_date):
                        continue
                    seen.add(nb)
                    found.append(dict(nb_u))
                    nxt.append(nb)
                    if len(found) >= max_neighbors:
                        return found
            frontier = nxt
        return found

    def _rerank(
        self,
        query: str,
        candidates: list[dict[str, Any]],
        *,
        top_n: int,
    ) -> list[dict[str, Any]]:
        if not candidates:
            return []
        if self.rerank_fn is not None:
            return self.rerank_fn(query, candidates, top_n)
        if self.ai_client is not None:
            docs = [
                f"{c.get('context_header') or ''}\n{c.get('text', '')}".strip()[:2400]
                for c in candidates
            ]
            ranked = self.ai_client.rerank(query, docs, top_n=min(top_n, len(docs)))
            out: list[dict[str, Any]] = []
            for rank, item in enumerate(ranked, start=1):
                d = dict(candidates[int(item["index"])])
                d["rerank_score"] = float(item.get("relevance_score", 0.0))
                d["rank"] = rank
                out.append(d)
            return out
        # Offline fallback: giữ nguyên thứ tự RRF / ưu tiên ontology seed
        ranked_fb = sorted(
            candidates,
            key=lambda c: (float(c.get("rrf_score", 0.0)) + float(c.get("seed_boost", 0.0))),
            reverse=True,
        )[:top_n]
        for rank, c in enumerate(ranked_fb, start=1):
            c["rank"] = rank
        return ranked_fb

    # ------------------------------------------------------------------
    # Truy xuất 1 lát cắt thời gian & Hợp nhất đa lát cắt
    # ------------------------------------------------------------------

    def _retrieve_slice(
        self,
        query: str,
        plan: DecompositionPlan | None,
        *,
        slice_date: str | None,
        query_vec: np.ndarray | list[float] | None,
        slice_top_k: int,
        is_compare: bool,
        enable_semantic: bool = True,
    ) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
        dense_hits = (
            self._dense_search(
                query,
                top_k=self.dense_top_k,
                event_date=slice_date,
                query_vec=query_vec,
            )
            if enable_semantic
            else []
        )
        bm25_hits = self.bm25.search(query, top_k=self.bm25_top_k, event_date=slice_date)

        ranked_lists: list[list[dict[str, Any]]] = []
        if dense_hits:
            ranked_lists.append(dense_hits)
        if bm25_hits:
            ranked_lists.append(bm25_hits)

        target_map: dict[str, set[str]] = defaultdict(set)
        seed_priority_uids: list[str] = []

        # Tầng 2: C1 Sub-queries & Ontology Seed Units (lọc đúng hiệu lực slice_date)
        if self.enable_condition_decomposition and plan is not None:
            for sq in plan.sub_queries:
                if slice_date is not None and sq.target_date != slice_date:
                    continue
                sq_bm25 = self.bm25.search(sq.query_text, top_k=5, event_date=slice_date)
                if sq_bm25:
                    ranked_lists.append(sq_bm25)
                    for hit in sq_bm25[:3]:
                        target_map[hit["unit_id"]].add(sq.target_id)
                for suid in sq.seed_unit_ids:
                    u = self.unit_map.get(suid)
                    if u is not None and _unit_valid_at(u, slice_date):
                        target_map[suid].add(sq.target_id)
                        seed_priority_uids.append(suid)

        candidates = reciprocal_rank_fusion(ranked_lists, k=self.rrf_k, top_n=28) if ranked_lists else []
        cand_map = {c["unit_id"]: c for c in candidates}

        # Bảo vệ top kết quả truy xuất trực tiếp từ câu hỏi gốc (chống "đường hầm Ontology" khi hỏi đa chủ đề)
        direct_top_uids: list[str] = []
        for src in (dense_hits[:4], bm25_hits[:4]):
            for hit in src:
                uid = hit["unit_id"]
                if uid not in direct_top_uids:
                    direct_top_uids.append(uid)
                if uid in cand_map:
                    cand_map[uid]["seed_boost"] = max(float(cand_map[uid].get("seed_boost", 0.0)), 0.010)

        # Đưa các Ontology Seed Units hợp lệ vào bể ứng viên kèm nhãn điều kiện/ngoại lệ
        for suid in dict.fromkeys(seed_priority_uids):
            if suid in cand_map:
                cand_map[suid]["seed_boost"] = max(float(cand_map[suid].get("seed_boost", 0.0)), 0.016)
            else:
                u = dict(self.unit_map[suid])
                u["rrf_score"] = 0.014
                u["seed_boost"] = 0.016
                cand_map[suid] = u
                candidates.append(u)

        # Tầng 3: Temporal-aware 1–2 hop Graph Expansion
        if self.enable_graph_expansion:
            graph_seeds = [c["unit_id"] for c in candidates[:6]] + list(dict.fromkeys(seed_priority_uids))[:4]
            neighbors = self._expand_graph(
                list(dict.fromkeys(graph_seeds)),
                event_date=slice_date,
                max_neighbors=12,
                include_temporal_pairs=is_compare,
            )
            for nb in neighbors:
                uid = nb["unit_id"]
                if uid not in cand_map:
                    nb["rrf_score"] = 0.008
                    cand_map[uid] = nb
                    candidates.append(nb)

        # Tầng 4: Cross-Encoder Rerank + Bảo lưu slot cho Ontology Seed / Exception quan trọng
        reranked = self._rerank(query, candidates, top_n=min(len(candidates), max(slice_top_k + 4, 14)))
        selected: list[dict[str, Any]] = []
        selected_ids: set[str] = set()

        # Lấy top (slice_top_k - 2) điểm rerank cao nhất trước
        core_quota = max(1, slice_top_k - 2) if (self.enable_condition_decomposition and seed_priority_uids) else slice_top_k
        for p in reranked[:core_quota]:
            selected.append(p)
            selected_ids.add(p["unit_id"])

        # Bảo lưu tối đa 2 slot cho Ontology Seed Unit (điều kiện/ngoại lệ hoặc bản sửa đổi 2026) chưa lọt top
        if self.enable_condition_decomposition and len(selected) < slice_top_k:
            for p in reranked[core_quota:]:
                if len(selected) >= slice_top_k:
                    break
                if p["unit_id"] in target_map and p["unit_id"] not in selected_ids:
                    selected.append(p)
                    selected_ids.add(p["unit_id"])

        # Bảo lưu tối thiểu 2 slot cho kết quả truy xuất trực tiếp từ câu hỏi gốc (chống lọt điều luật liên ngành)
        if slice_top_k >= 6:
            direct_in_selected = sum(1 for uid in direct_top_uids[:4] if uid in selected_ids)
            if direct_in_selected < 2:
                for duid in direct_top_uids[:4]:
                    if duid in selected_ids or duid not in cand_map:
                        continue
                    if len(selected) < slice_top_k:
                        selected.append(cand_map[duid])
                        selected_ids.add(duid)
                    else:
                        # Thay thế phần tử cuối không thuộc direct_top_uids
                        for ridx in range(len(selected) - 1, -1, -1):
                            if selected[ridx]["unit_id"] not in direct_top_uids[:4]:
                                selected_ids.discard(selected[ridx]["unit_id"])
                                selected[ridx] = cand_map[duid]
                                selected_ids.add(duid)
                                break
                    direct_in_selected += 1
                    if direct_in_selected >= 2:
                        break

        # Lấp đầy các slot còn lại theo thứ tự rerank
        for p in reranked:
            if len(selected) >= slice_top_k:
                break
            if p["unit_id"] not in selected_ids:
                selected.append(p)
                selected_ids.add(p["unit_id"])

        evidence_by_target: dict[str, list[str]] = defaultdict(list)
        for rank, p in enumerate(selected, start=1):
            uid = p["unit_id"]
            targets = sorted(target_map.get(uid, ()))
            p["matched_targets"] = targets
            p["rank"] = rank
            for tid in targets:
                evidence_by_target[tid].append(uid)

        return selected, dict(evidence_by_target)

    def retrieve(
        self,
        query: str,
        analysis: QueryAnalysis,
        plan: DecompositionPlan | None = None,
        *,
        query_vec: np.ndarray | list[float] | None = None,
        enable_semantic: bool = True,
    ) -> RetrievedEvidenceBundle:
        """Truy xuất bằng chứng đầy đủ (đơn lát cắt hoặc song song 2 lát cắt cho Q6_compare)."""
        t0 = time.perf_counter()
        if not self.enable_temporal_filter:
            passages, ev_map = self._retrieve_slice(
                query,
                plan,
                slice_date=None,
                query_vec=query_vec,
                slice_top_k=self.final_top_k,
                is_compare=False,
                enable_semantic=enable_semantic,
            )
            return RetrievedEvidenceBundle(
                passages=passages,
                evidence_by_target=ev_map,
                dates_queried=[],
                retrieval_sec=round(time.perf_counter() - t0, 4),
            )

        if analysis.comparison_date:
            half_k = max(5, (self.final_top_k + 1) // 2)
            p_new, m_new = self._retrieve_slice(
                query,
                plan,
                slice_date=analysis.event_date,
                query_vec=query_vec,
                slice_top_k=half_k,
                is_compare=True,
                enable_semantic=enable_semantic,
            )
            p_old, m_old = self._retrieve_slice(
                query,
                plan,
                slice_date=analysis.comparison_date,
                query_vec=query_vec,
                slice_top_k=half_k,
                is_compare=True,
                enable_semantic=enable_semantic,
            )
            # Xen kẽ 2 lát cắt để cả mốc mới & mốc cũ đều xuất hiện ngay trong Top-5!
            merged: list[dict[str, Any]] = []
            seen: set[str] = set()
            for i in range(max(len(p_new), len(p_old))):
                for src in (p_new, p_old):
                    if i < len(src) and src[i]["unit_id"] not in seen:
                        merged.append(src[i])
                        seen.add(src[i]["unit_id"])
                        if len(merged) >= self.final_top_k:
                            break
                if len(merged) >= self.final_top_k:
                    break
            for rank, p in enumerate(merged, start=1):
                p["rank"] = rank

            merged_map: dict[str, list[str]] = defaultdict(list)
            for m in (m_new, m_old):
                for tid, uids in m.items():
                    for uid in uids:
                        if uid in seen and uid not in merged_map[tid]:
                            merged_map[tid].append(uid)

            return RetrievedEvidenceBundle(
                passages=merged,
                evidence_by_target=dict(merged_map),
                dates_queried=[analysis.event_date, analysis.comparison_date],
                retrieval_sec=round(time.perf_counter() - t0, 4),
            )

        passages, ev_map = self._retrieve_slice(
            query,
            plan,
            slice_date=analysis.event_date,
            query_vec=query_vec,
            slice_top_k=self.final_top_k,
            is_compare=False,
            enable_semantic=enable_semantic,
        )
        return RetrievedEvidenceBundle(
            passages=passages,
            evidence_by_target=ev_map,
            dates_queried=[analysis.event_date],
            retrieval_sec=round(time.perf_counter() - t0, 4),
        )

    def retrieve_for_missing_requirement(
        self,
        req_id: str,
        req_query: str,
        seed_unit_ids: list[str],
        *,
        target_date: str | None,
        existing_unit_ids: set[str],
        max_new: int = 2,
    ) -> list[dict[str, Any]]:
        """Truy xuất bổ sung 1 vòng cho Corrective Retrieval Loop (Module 4 — C3)."""
        added: list[dict[str, Any]] = []
        seen = set(existing_unit_ids)
        dt = target_date if self.enable_temporal_filter else None

        # 1. Ưu tiên nạp trực tiếp điều khoản governed_by hợp lệ còn thiếu
        for suid in seed_unit_ids:
            if suid in seen:
                continue
            u = self.unit_map.get(suid)
            if u is not None and _unit_valid_at(u, dt):
                d = dict(u)
                d["matched_targets"] = [req_id]
                d["corrective_source"] = "ontology_seed"
                added.append(d)
                seen.add(suid)
                if len(added) >= max_new:
                    return added

        # 2. Bổ sung bằng BM25 nhắm đích vào mô tả điều kiện/ngoại lệ
        for hit in self.bm25.search(req_query, top_k=5, event_date=dt):
            uid = hit["unit_id"]
            if uid in seen:
                continue
            d = dict(hit)
            d["matched_targets"] = [req_id]
            d["corrective_source"] = "bm25_corrective"
            added.append(d)
            seen.add(uid)
            if len(added) >= max_new:
                break

        return added
