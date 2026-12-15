"""Pipeline hoàn chỉnh M5 — CT-LegalRAG (Phase 4 — P4.5 & P4.6 + Ablation Study Phase 5).

Kết nối trọn vẹn 5 module:
  Module 1: QueryUnderstandingModule
  Module 2: ConditionExtractor (C1: graph_guided | prompt_only)
  Module 3: CTTemporalGraphRetriever (C2: Hybrid Dense+BM25+Temporal+Graph+Rerank)
  Module 4: ConditionVerifier (C3: Matrix + Corrective Loop + Consistency Guard)
  Module 5: StructuredAnswerGenerator (5-section synthesis + Citation Post-check)

Hỗ trợ 6 cấu hình Ablation Study chuẩn cho Phase 5 (`ABLATION_PRESETS`) bằng 1 dòng cấu hình.
"""

from __future__ import annotations

import time
from typing import Any, Callable, Literal

import numpy as np
from neo4j import Driver
from pydantic import BaseModel
from qdrant_client import QdrantClient

from ct_legalrag.config import Settings, get_settings, load_experiment_config
from ct_legalrag.evaluation.schemas import (
    ConditionAssessment,
    ExceptionAssessment,
    PredictionRecord,
)
from ct_legalrag.generation.answer_generator import StructuredAnswerGenerator, sanitize_citations
from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient, extract_json_object, strip_qwen_think
from ct_legalrag.indexing.build_bm25 import LegalBM25Index
from ct_legalrag.indexing.build_graph import create_driver
from ct_legalrag.reasoning.condition_extractor import (
    ConditionExtractor,
    DecompositionPlan,
    OntologyKnowledgeBase,
)
from ct_legalrag.reasoning.query_understanding import DEFAULT_REF_DATE, QueryUnderstandingModule
from ct_legalrag.reasoning.verifier import ConditionVerifier
from ct_legalrag.retrieval.baselines import SYSTEM_PROMPT_LEGAL_QA, VALID_VERDICTS, _format_evidence_block
from ct_legalrag.retrieval.ct_retriever import CTTemporalGraphRetriever


class CTLegalRAGConfig(BaseModel):
    """Cấu hình bật/tắt từng đóng góp C1/C2/C3 (khớp `configs/experiment.yaml`)."""

    system_name: str = "M5_ct_legalrag"
    enable_query_understanding: bool = True
    use_llm_query_understanding: bool = False
    enable_condition_decomposition: bool = True
    decomposition_strategy: Literal["graph_guided", "prompt_only"] = "graph_guided"
    enable_temporal_filter: bool = True
    enable_graph_expansion: bool = True
    enable_condition_verifier: bool = True
    enable_corrective_loop: bool = True
    max_corrective_iterations: int = 1
    enable_citation_postcheck: bool = True
    dense_top_k: int = 20
    bm25_top_k: int = 20
    rrf_k: int = 60
    final_top_k: int = 10
    default_reference_date: str = DEFAULT_REF_DATE


# 6 biến thể chuẩn cho Ablation Study (Phase 5 — P5.2)
ABLATION_PRESETS: dict[str, dict[str, Any]] = {
    "M5_ct_legalrag": {},
    "M5_wo_decomposition": {
        "system_name": "M5_wo_decomposition",
        "enable_condition_decomposition": False,
    },
    "M5_wo_temporal": {
        "system_name": "M5_wo_temporal",
        "enable_temporal_filter": False,
    },
    "M5_wo_graph": {
        "system_name": "M5_wo_graph",
        "enable_graph_expansion": False,
    },
    "M5_wo_verifier": {
        "system_name": "M5_wo_verifier",
        "enable_condition_verifier": False,
    },
    "M5_wo_corrective_loop": {
        "system_name": "M5_wo_corrective_loop",
        "enable_corrective_loop": False,
        "max_corrective_iterations": 0,
    },
    "M5_prompt_only_decomp": {
        "system_name": "M5_prompt_only_decomp",
        "decomposition_strategy": "prompt_only",
    },
}


def build_ct_config(preset_name: str = "M5_ct_legalrag") -> CTLegalRAGConfig:
    """Khởi tạo cấu hình từ `configs/experiment.yaml` kèm override theo preset Ablation."""
    exp = load_experiment_config()
    ct_raw = exp.get("ct_legalrag", {})
    ret_raw = exp.get("retrieval", {})
    base_kwargs: dict[str, Any] = {
        "system_name": preset_name,
        "enable_query_understanding": bool(ct_raw.get("enable_query_understanding", True)),
        "use_llm_query_understanding": bool(ct_raw.get("use_llm_query_understanding", False)),
        "enable_condition_decomposition": bool(ct_raw.get("enable_condition_decomposition", True)),
        "decomposition_strategy": ct_raw.get("decomposition_strategy", "graph_guided"),
        "enable_temporal_filter": bool(ct_raw.get("enable_temporal_filter", True)),
        "enable_graph_expansion": bool(ct_raw.get("enable_graph_expansion", True)),
        "enable_condition_verifier": bool(ct_raw.get("enable_condition_verifier", True)),
        "enable_corrective_loop": bool(ct_raw.get("enable_corrective_loop", True)),
        "max_corrective_iterations": int(ct_raw.get("max_corrective_iterations", 1)),
        "enable_citation_postcheck": bool(ct_raw.get("enable_citation_postcheck", True)),
        "dense_top_k": int(ret_raw.get("dense_top_k", 20)),
        "bm25_top_k": int(ret_raw.get("bm25_top_k", 20)),
        "rrf_k": int(ret_raw.get("rrf_k", 60)),
        "final_top_k": int(ret_raw.get("ct_final_top_k", 10)),
        "default_reference_date": exp.get("experiment", {}).get(
            "default_reference_date", DEFAULT_REF_DATE
        ),
    }
    base_kwargs.update(ABLATION_PRESETS.get(preset_name, {}))
    return CTLegalRAGConfig(**base_kwargs)


class CTLegalRAGPipeline:
    """Hệ thống đề xuất M5 — Condition-aware Temporal Legal RAG (5 modules end-to-end)."""

    def __init__(
        self,
        config: CTLegalRAGConfig | None = None,
        *,
        settings: Settings | None = None,
        ai_client: UnifiedKaggleAIClient | None = None,
        qdrant_client: QdrantClient | None = None,
        neo4j_driver: Driver | None = None,
        bm25_index: LegalBM25Index | None = None,
        ontology_kb: OntologyKnowledgeBase | None = None,
        corpus_vecs: np.ndarray | None = None,
        rerank_fn: Callable[[str, list[dict[str, Any]], int], list[dict[str, Any]]] | None = None,
        offline_mode: bool = False,
    ) -> None:
        self.cfg = config or build_ct_config("M5_ct_legalrag")
        self.settings = settings or get_settings()
        self.ontology_kb = ontology_kb or OntologyKnowledgeBase()
        self._owns_neo4j = False

        if offline_mode:
            self.ai = ai_client
            self.qdrant = qdrant_client
            self.neo4j = neo4j_driver
        else:
            self.ai = ai_client or UnifiedKaggleAIClient(self.settings)
            self.qdrant = qdrant_client or QdrantClient(
                url=self.settings.qdrant_url,
                api_key=self.settings.qdrant_api_key or None,
                timeout=30,
                check_compatibility=False,
            )
            if neo4j_driver is not None:
                self.neo4j = neo4j_driver
            else:
                self.neo4j = create_driver(self.settings)
                self._owns_neo4j = True

        self.module1_qu = QueryUnderstandingModule(
            llm_client=self.ai,
            default_ref_date=self.cfg.default_reference_date,
            use_llm=self.cfg.use_llm_query_understanding and (self.ai is not None),
        )
        self.module2_decomp = ConditionExtractor(
            ontology_kb=self.ontology_kb,
            neo4j_driver=self.neo4j,
            neo4j_database=self.settings.neo4j_database,
            llm_client=self.ai,
            strategy=self.cfg.decomposition_strategy,
        )
        self.module3_retriever = CTTemporalGraphRetriever(
            bm25_index=bm25_index,
            qdrant_client=self.qdrant,
            qdrant_collection=self.settings.qdrant_collection_name,
            neo4j_driver=self.neo4j,
            neo4j_database=self.settings.neo4j_database,
            ai_client=self.ai,
            corpus_vecs=corpus_vecs,
            rerank_fn=rerank_fn,
            dense_top_k=self.cfg.dense_top_k,
            bm25_top_k=self.cfg.bm25_top_k,
            rrf_k=self.cfg.rrf_k,
            final_top_k=self.cfg.final_top_k,
            enable_temporal_filter=self.cfg.enable_temporal_filter,
            enable_graph_expansion=self.cfg.enable_graph_expansion,
            enable_condition_decomposition=self.cfg.enable_condition_decomposition,
        )
        self.module4_verifier = ConditionVerifier(
            llm_client=self.ai,
            enable_corrective_loop=self.cfg.enable_corrective_loop,
            max_corrective_iterations=self.cfg.max_corrective_iterations,
        )
        self.module5_generator = StructuredAnswerGenerator(
            llm_client=self.ai,
            enable_temporal_filter=self.cfg.enable_temporal_filter,
            enable_citation_postcheck=self.cfg.enable_citation_postcheck,
        )

    def close(self) -> None:
        if self._owns_neo4j and self.neo4j is not None:
            self.neo4j.close()

    def predict(
        self,
        item: dict[str, Any],
        *,
        query_vec: np.ndarray | list[float] | None = None,
    ) -> PredictionRecord:
        t0 = time.perf_counter()
        query = item["query"]
        total_p_tok = 0
        total_c_tok = 0

        # Module 1: Query Understanding
        analysis = self.module1_qu.analyze(query)

        # Module 2 (C1): Condition & Exception Decomposition
        plan: DecompositionPlan | None = None
        if self.cfg.enable_condition_decomposition:
            plan = self.module2_decomp.decompose(query, analysis)

        # Module 3 (C2): Hybrid Temporal Graph Retrieval
        bundle = self.module3_retriever.retrieve(query, analysis, plan, query_vec=query_vec)

        # Nhánh Ablation `w/o Verifier` (bỏ Module 4 -> sinh trực tiếp 1 bước từ bằng chứng)
        if not self.cfg.enable_condition_verifier:
            return self._direct_generate_without_verifier(item, analysis, bundle, t0)

        # Module 4 (C3): Condition & Exception Verification + Corrective Loop + Consistency Guard
        eff_plan = plan or DecompositionPlan(strategy="prompt_only", legal_events=analysis.legal_events)
        matrix, bundle = self.module4_verifier.verify(
            query,
            analysis,
            eff_plan,
            bundle,
            retriever=self.module3_retriever,
        )
        total_p_tok += matrix.prompt_tokens
        total_c_tok += matrix.completion_tokens

        # Module 5: Structured Verified Answer Generation + Citation Post-check
        gen = self.module5_generator.generate(
            query,
            analysis,
            matrix,
            bundle,
            self.module3_retriever.unit_map,
        )
        total_p_tok += gen["prompt_tokens"]
        total_c_tok += gen["completion_tokens"]

        checked_conds = [
            ConditionAssessment(
                condition_id=c.condition_id,
                description=c.description,
                status=c.status,
                citation=c.citation,
            )
            for c in matrix.conditions
        ]
        checked_excs = [
            ExceptionAssessment(
                exception_id=e.exception_id,
                description=e.description,
                status=e.status,
                citation=e.citation,
            )
            for e in matrix.exceptions
        ]

        return PredictionRecord(
            id=item["id"],
            system_name=self.cfg.system_name,
            predicted_verdict=matrix.consistent_verdict,
            retrieved_unit_ids=[p["unit_id"] for p in bundle.passages],
            cited_unit_ids=gen["cited_unit_ids"],
            checked_conditions=checked_conds,
            checked_exceptions=checked_excs,
            answer_text=gen["answer_text"],
            detected_event_date=analysis.event_date if self.cfg.enable_temporal_filter else None,
            latency_sec=round(time.perf_counter() - t0, 4),
            prompt_tokens=total_p_tok,
            completion_tokens=total_c_tok,
        )

    def _direct_generate_without_verifier(
        self,
        item: dict[str, Any],
        analysis: Any,
        bundle: Any,
        t0: float,
    ) -> PredictionRecord:
        retrieved_ids = [p["unit_id"] for p in bundle.passages]
        allowed_dates = [analysis.event_date] + (
            [analysis.comparison_date] if analysis.comparison_date else []
        )
        if self.ai is None:
            cited = sanitize_citations(
                [],
                retrieved_ids,
                None,
                self.module3_retriever.unit_map,
                allowed_dates=allowed_dates,
                enable_temporal_filter=self.cfg.enable_temporal_filter,
                enable_postcheck=self.cfg.enable_citation_postcheck,
            )
            return PredictionRecord(
                id=item["id"],
                system_name=self.cfg.system_name,
                predicted_verdict="FACTUAL_EXPLANATION",
                retrieved_unit_ids=retrieved_ids,
                cited_unit_ids=cited,
                answer_text="Offline w/o verifier.",
                detected_event_date=analysis.event_date if self.cfg.enable_temporal_filter else None,
                latency_sec=round(time.perf_counter() - t0, 4),
            )

        user_prompt = (
            f"CÂU HỎI NGƯỜI DÙNG:\n{item['query']}\n\n"
            f"BẰNG CHỨNG PHÁP LUẬT ĐƯỢC TRUY XUẤT:\n{_format_evidence_block(bundle.passages)}\n\n"
            "Hãy phân tích kỹ và trả về JSON theo đúng định dạng yêu cầu."
        )
        res = self.ai.chat_json(SYSTEM_PROMPT_LEGAL_QA, user_prompt, max_tokens=1024, temperature=0.0, seed=42)
        parsed = res.get("parsed") or extract_json_object(res.get("raw_text", ""))
        verdict = parsed.get("predicted_verdict", "FACTUAL_EXPLANATION")
        if verdict not in VALID_VERDICTS:
            verdict = "FACTUAL_EXPLANATION"
        raw_cited = [str(c).strip() for c in (parsed.get("cited_unit_ids") or []) if isinstance(c, str) and c.strip()]
        cited = sanitize_citations(
            raw_cited,
            retrieved_ids,
            None,
            self.module3_retriever.unit_map,
            allowed_dates=allowed_dates,
            enable_temporal_filter=self.cfg.enable_temporal_filter,
            enable_postcheck=self.cfg.enable_citation_postcheck,
        )
        return PredictionRecord(
            id=item["id"],
            system_name=self.cfg.system_name,
            predicted_verdict=verdict,
            retrieved_unit_ids=retrieved_ids,
            cited_unit_ids=cited,
            answer_text=str(parsed.get("answer_text") or strip_qwen_think(res.get("raw_text", ""))),
            detected_event_date=analysis.event_date if self.cfg.enable_temporal_filter else None,
            latency_sec=round(time.perf_counter() - t0, 4),
            prompt_tokens=int(res.get("prompt_tokens", 0)),
            completion_tokens=int(res.get("completion_tokens", 0)),
        )
