"""Các module suy luận lõi của CT-LegalRAG (Phase 4: P4.1, P4.2, P4.4)."""

from ct_legalrag.reasoning.condition_extractor import (
    ConditionExtractor,
    DecompositionPlan,
    DecomposedCondition,
    DecomposedException,
    OntologyKnowledgeBase,
    SubQuery,
)
from ct_legalrag.reasoning.query_understanding import (
    CANONICAL_LEGAL_EVENTS,
    QueryAnalysis,
    QueryUnderstandingModule,
    extract_temporal_dates,
)
from ct_legalrag.reasoning.verifier import (
    ConditionEvidenceMatrix,
    ConditionVerificationItem,
    ConditionVerifier,
    ExceptionVerificationItem,
    derive_consistent_verdict,
)

__all__ = [
    "CANONICAL_LEGAL_EVENTS",
    "QueryAnalysis",
    "QueryUnderstandingModule",
    "extract_temporal_dates",
    "OntologyKnowledgeBase",
    "DecomposedCondition",
    "DecomposedException",
    "SubQuery",
    "DecompositionPlan",
    "ConditionExtractor",
    "ConditionVerificationItem",
    "ExceptionVerificationItem",
    "ConditionEvidenceMatrix",
    "ConditionVerifier",
    "derive_consistent_verdict",
]
