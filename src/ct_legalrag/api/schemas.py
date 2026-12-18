"""Pydantic schemas cho REST API của CT-LegalRAG (Phase 6 — P6.1)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class HistoryTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Câu hỏi tình huống pháp luật lao động")
    actor_role: Literal["auto", "employee", "employer", "both"] = "auto"
    event_date: str | None = Field(
        default=None,
        description="Ngày xảy ra sự việc định dạng YYYY-MM-DD (để trống sẽ tự trích xuất)",
    )
    conversation_history: list[HistoryTurn] = Field(
        default_factory=list,
        description="Lịch sử trao đổi trong cùng phiên tư vấn để hỗ trợ hỏi đáp nối tiếp",
    )
    compare_naive: bool = Field(
        default=False,
        description="Bật đối chiếu song song với M1 Naive RAG (tùy chọn học thuật)",
    )
    use_llm: bool = Field(
        default=True,
        description="Dùng LLM endpoint trong .env nếu sẵn sàng; tự động fallback sang chế độ kiểm chứng cục bộ",
    )
    reasoning_mode: Literal["fast", "deep"] = Field(
        default="fast",
        description="Chế độ suy luận: 'fast' (Tiêu chuẩn — gemini-3.5-flash-lite) hoặc 'deep' (Chuyên sâu — gemini-3.8-flash)",
    )
    mask_pii: bool = Field(
        default=False,
        description="Bật lớp ẩn danh PII (che CCCD, SĐT, email, họ tên) cục bộ trước khi gửi tới cloud LLM",
    )


class CitationDetail(BaseModel):
    unit_id: str
    display_label: str = ""
    doc_code: str
    doc_title: str = ""
    version_tag: str
    article_number: str = ""
    effective_from: str
    effective_to: str | None = None
    status: str = "active"
    context_header: str = ""
    excerpt: str = ""
    is_valid_at_event_date: bool = True


class ConditionCheckItem(BaseModel):
    condition_id: str
    description: str
    status: str
    citation: str | None = None
    rationale: str = ""


class ExceptionCheckItem(BaseModel):
    exception_id: str
    description: str
    effect: str = "prohibits_termination"
    status: str
    citation: str | None = None
    rationale: str = ""


class GraphTraceEdge(BaseModel):
    source_id: str
    relation: str
    target_id: str
    effective_date: str | None = None


class NaiveComparisonPayload(BaseModel):
    system_name: str = "M1_naive_rag"
    predicted_verdict: str
    answer_text: str
    citations: list[CitationDetail] = Field(default_factory=list)
    temporal_warnings: list[str] = Field(default_factory=list)


class CalculationItem(BaseModel):
    tool_name: str
    title: str
    summary_vi: str
    legal_basis: str


class QueryResponse(BaseModel):
    query: str
    rewritten_query: str | None = None
    mode: Literal["live_llm", "offline_verified_demo"]
    model_used: str | None = None
    semantic_search_used: bool = False
    pii_masked_count: int = 0
    actor_role: str
    question_intent: str
    legal_events: list[str]
    event_date: str
    comparison_date: str | None = None
    extracted_facts: list[str] = Field(default_factory=list)
    predicted_verdict: str
    verdict_label_vi: str
    guard_reason: str = ""
    answer_text: str
    calculations: list[CalculationItem] = Field(default_factory=list)
    conditions: list[ConditionCheckItem] = Field(default_factory=list)
    exceptions: list[ExceptionCheckItem] = Field(default_factory=list)
    missing_info_questions: list[str] = Field(default_factory=list)
    citations: list[CitationDetail] = Field(default_factory=list)
    graph_trace: list[GraphTraceEdge] = Field(default_factory=list)
    naive_comparison: NaiveComparisonPayload | None = None
    latency_sec: float = 0.0
    disclaimer: str = (
        "Lưu ý miễn trừ trách nhiệm: Kết quả do hệ thống AI nghiên cứu CT-LegalRAG tổng hợp "
        "từ văn bản pháp luật chính thức, chỉ mang tính tham khảo học thuật và không thay thế ý kiến tư vấn của luật sư."
    )


class ArticleVersionSummary(BaseModel):
    unit_id: str
    version_tag: str
    effective_from: str
    effective_to: str | None = None
    status: str = "active"
    amending_doc_code: str | None = None


class ArticleDetailResponse(BaseModel):
    unit_id: str
    doc_code: str
    doc_title: str = ""
    version_tag: str
    hierarchy_level: str
    article_number: str = ""
    effective_from: str
    effective_to: str | None = None
    status: str = "active"
    context_header: str = ""
    text: str
    version_history: list[ArticleVersionSummary] = Field(default_factory=list)
    related_edges: list[GraphTraceEdge] = Field(default_factory=list)


class ServiceHealthItem(BaseModel):
    status: Literal["ok", "unavailable", "offline"]
    detail: str = ""


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    corpus_units: int
    ontology_events: int
    services: dict[str, ServiceHealthItem]


class DemoScenarioItem(BaseModel):
    id: str
    title: str
    tag: str
    actor_role: Literal["employee", "employer", "both"]
    event_date: str
    query: str
    highlight_vi: str


class BenchmarkResultsResponse(BaseModel):
    main_table: list[dict[str, Any]] = Field(default_factory=list)
    ablation_table: list[dict[str, Any]] = Field(default_factory=list)
    chunking_table: list[dict[str, Any]] = Field(default_factory=list)


class DocumentSummaryItem(BaseModel):
    doc_code: str
    title: str
    doc_type: str = ""
    effective_from: str = ""
    effective_to: str | None = None
    status: str = "active"
    article_count: int = 0
    unit_count: int = 0


class ArticleSearchHit(BaseModel):
    unit_id: str
    display_label: str
    doc_code: str
    doc_title: str
    version_tag: str
    hierarchy_level: str
    article_number: str = ""
    effective_from: str
    effective_to: str | None = None
    status: str = "active"
    context_header: str = ""
    excerpt: str = ""


class ArticleSearchResponse(BaseModel):
    total: int
    items: list[ArticleSearchHit] = Field(default_factory=list)


class DocumentRiskItem(BaseModel):
    finding_id: str
    severity: Literal["HIGH", "MEDIUM", "LOW"]
    title: str
    excerpt: str
    explanation: str
    legal_basis: str
    citation_unit_id: str
    recommendation: str


class DocumentAnalyzeResponse(BaseModel):
    filename: str
    file_type: str
    char_count: int
    sections: int
    doc_kind: str
    event_date: str
    mode: Literal["live_llm", "offline_verified_demo"]
    model_used: str | None = None
    pii_masked_count: int = 0
    overall_risk: Literal["HIGH", "MEDIUM", "LOW"]
    extracted_fields: dict[str, str] = Field(default_factory=dict)
    findings: list[DocumentRiskItem] = Field(default_factory=list)
    citations: list[CitationDetail] = Field(default_factory=list)
    summary_vi: str
    detailed_review: str
    latency_sec: float = 0.0


class SessionPayload(BaseModel):
    id: str = Field(..., min_length=2, max_length=120)
    title: str = Field(default="Phiên tư vấn mới", max_length=160)
    pinned: bool = False
    createdAt: int
    updatedAt: int
    messages: list[dict[str, Any]] = Field(default_factory=list)


class FeedbackCreateRequest(BaseModel):
    session_id: str | None = None
    message_id: str = Field(..., min_length=1, max_length=120)
    query_text: str = Field(..., min_length=1, max_length=2000)
    verdict: str | None = None
    rating: Literal["up", "down"]
    reason: str | None = None
    note: str | None = None


class FeedbackItemResponse(BaseModel):
    id: str
    session_id: str | None = None
    message_id: str
    rating: Literal["up", "down"]
    reason: str | None = None
    note: str | None = None
    created_at: int


class FeedbackStatsResponse(BaseModel):
    total: int
    up_count: int
    down_count: int
    satisfaction_rate: float
    top_reasons: list[dict[str, Any]] = Field(default_factory=list)
