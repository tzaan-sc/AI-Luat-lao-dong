"""Ứng dụng FastAPI cho CT-LegalRAG Demo & Verification UI (Phase 6 — P6.1).

Chạy local:
    uv run uvicorn ct_legalrag.api.main:app --reload --port 8000
Swagger docs:
    http://localhost:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from ct_legalrag.api.schemas import (
    ArticleDetailResponse,
    ArticleSearchResponse,
    BenchmarkResultsResponse,
    DemoScenarioItem,
    DocumentAnalyzeResponse,
    DocumentSummaryItem,
    FeedbackCreateRequest,
    FeedbackItemResponse,
    FeedbackStatsResponse,
    HealthResponse,
    QueryRequest,
    QueryResponse,
    SessionPayload,
)
from ct_legalrag.api.service import DEMO_SCENARIOS, get_service
from ct_legalrag.api.storage import get_store

app = FastAPI(
    title="CT-LegalRAG API — Vietnamese Labor Law QA",
    description=(
        "REST API cho hệ thống Hỏi đáp Pháp luật Lao động Việt Nam có nhận thức điều kiện, "
        "ngoại lệ và hiệu lực văn bản theo thời gian (Condition-aware Temporal Legal RAG)."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    return get_service().health()


@app.get("/api/v1/demo-scenarios", response_model=list[DemoScenarioItem], tags=["Demo"])
def list_demo_scenarios() -> list[DemoScenarioItem]:
    return DEMO_SCENARIOS


@app.get("/api/v1/benchmark-results", response_model=BenchmarkResultsResponse, tags=["Research"])
def get_benchmark_results() -> BenchmarkResultsResponse:
    return get_service().get_benchmark_results()


@app.post("/api/v1/query", response_model=QueryResponse, tags=["Legal QA"])
def query_legal_qa(req: QueryRequest) -> QueryResponse:
    return get_service().query(req)


@app.post("/api/v1/query/stream", tags=["Legal QA"])
def query_legal_qa_stream(req: QueryRequest) -> StreamingResponse:
    """P9.2: Streaming tiến trình 4 bước thật + nội dung phản hồi theo chuẩn Server-Sent Events."""
    return StreamingResponse(
        get_service().query_stream(req),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/v1/documents/analyze", response_model=DocumentAnalyzeResponse, tags=["Document Audit"])
async def analyze_labor_document_endpoint(
    file: UploadFile = File(...),
    event_date: str = Form("2026-05-10"),
    mask_pii: bool = Form(True),
    use_llm: bool = Form(True),
) -> DocumentAnalyzeResponse:
    """P9.1: Tải lên và rà soát rủi ro Hợp đồng lao động / Quyết định (PDF, DOCX, TXT)."""
    content = await file.read()
    try:
        return get_service().analyze_document(
            file.filename or "document.txt",
            content,
            event_date=event_date,
            mask_pii_flag=mask_pii,
            use_llm=use_llm,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/sessions", response_model=list[SessionPayload], tags=["Sessions & Feedback"])
def list_saved_sessions(limit: int = 80) -> list[SessionPayload]:
    return [SessionPayload(**s) for s in get_store().list_sessions(limit=limit)]


@app.put("/api/v1/sessions/{session_id}", response_model=SessionPayload, tags=["Sessions & Feedback"])
def save_session(session_id: str, payload: SessionPayload) -> SessionPayload:
    data = payload.model_dump()
    data["id"] = session_id
    return SessionPayload(**get_store().upsert_session(data))


@app.delete("/api/v1/sessions/{session_id}", tags=["Sessions & Feedback"])
def delete_saved_session(session_id: str) -> dict[str, bool]:
    return {"deleted": get_store().delete_session(session_id)}


@app.post("/api/v1/feedback", response_model=FeedbackItemResponse, tags=["Sessions & Feedback"])
def submit_feedback(req: FeedbackCreateRequest) -> FeedbackItemResponse:
    saved = get_store().record_feedback(
        session_id=req.session_id,
        message_id=req.message_id,
        query_text=req.query_text,
        verdict=req.verdict,
        rating=req.rating,
        reason=req.reason,
        note=req.note,
    )
    return FeedbackItemResponse(**saved)


@app.get("/api/v1/feedback/stats", response_model=FeedbackStatsResponse, tags=["Sessions & Feedback"])
def get_feedback_stats() -> FeedbackStatsResponse:
    return FeedbackStatsResponse(**get_store().get_feedback_stats())


@app.get("/api/v1/documents", response_model=list[DocumentSummaryItem], tags=["Legal Corpus"])
def list_legal_documents() -> list[DocumentSummaryItem]:
    return get_service().list_documents()


@app.get("/api/v1/articles", response_model=ArticleSearchResponse, tags=["Legal Corpus"])
def search_legal_articles(
    q: str = "",
    doc_code: str | None = None,
    event_date: str | None = None,
    level: str = "Article",
    limit: int = 30,
) -> ArticleSearchResponse:
    return get_service().search_articles(
        q=q,
        doc_code=doc_code,
        event_date=event_date,
        level=level,
        limit=max(1, min(limit, 100)),
    )


@app.get("/api/v1/articles/{unit_id:path}", response_model=ArticleDetailResponse, tags=["Legal Corpus"])
def get_article_detail(unit_id: str) -> ArticleDetailResponse:
    article = get_service().get_article(unit_id)
    if article is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy đơn vị pháp luật: {unit_id}")
    return article
