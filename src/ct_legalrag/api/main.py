"""Ứng dụng FastAPI cho CT-LegalRAG Demo & Verification UI (Phase 6 & Phase 9–10).

Chạy local:
    uv run uvicorn ct_legalrag.api.main:app --reload --port 8000
Swagger docs:
    http://localhost:8000/docs
"""

from __future__ import annotations

import json
import logging
import threading
import time
import uuid
from collections import defaultdict, deque
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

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
from ct_legalrag.config import get_settings

logger = logging.getLogger("ct_legalrag.api")

_RATE_LIMITED_PATHS = {"/api/v1/query", "/api/v1/query/stream", "/api/v1/documents/analyze"}


class SlidingWindowRateLimiter:
    """Bộ giới hạn tần suất theo IP trên cửa sổ trượt 60 giây (Phase 10 — P10.4)."""

    def __init__(self, max_rpm: int = 60, window_seconds: int = 60, enabled: bool = True) -> None:
        self.max_rpm = max(1, max_rpm)
        self.window_seconds = max(1, window_seconds)
        self.enabled = enabled
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()

    def check(self, key: str, now: float | None = None) -> tuple[bool, int, int]:
        """Trả về `(allowed, remaining, retry_after_seconds)`."""
        if not self.enabled:
            return True, self.max_rpm, 0

        ts = time.monotonic() if now is None else now
        cutoff = ts - self.window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= self.max_rpm:
                retry_after = max(1, int(self.window_seconds - (ts - q[0])) + 1)
                return False, 0, retry_after
            q.append(ts)
            remaining = max(0, self.max_rpm - len(q))
            return True, remaining, 0


settings = get_settings()

app = FastAPI(
    title="CT-LegalRAG API — Vietnamese Labor Law QA",
    description=(
        "REST API cho hệ thống Hỏi đáp Pháp luật Lao động Việt Nam có nhận thức điều kiện, "
        "ngoại lệ và hiệu lực văn bản theo thời gian (Condition-aware Temporal Legal RAG)."
    ),
    version="2.0.0",
)

app.state.rate_limiter = SlidingWindowRateLimiter(
    max_rpm=settings.rate_limit_rpm,
    enabled=settings.rate_limit_enabled,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def structured_logging_and_rate_limit(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    client_ip = (
        (request.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        or (request.client.host if request.client else "unknown")
    )
    path = request.url.path
    t0 = time.perf_counter()

    limiter: SlidingWindowRateLimiter = getattr(
        app.state, "rate_limiter", SlidingWindowRateLimiter(enabled=False)
    )
    remaining_hdr: str | None = None
    if request.method == "POST" and path in _RATE_LIMITED_PATHS:
        allowed, remaining, retry_after = limiter.check(f"{client_ip}:{path}")
        remaining_hdr = str(remaining)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": (
                        f"Quá nhiều yêu cầu trong 1 phút (tối đa {limiter.max_rpm} lượt/phút). "
                        f"Vui lòng thử lại sau {retry_after} giây."
                    ),
                    "retry_after_sec": retry_after,
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-Request-ID": req_id,
                    "X-RateLimit-Remaining": "0",
                },
            )

    response = await call_next(request)
    dur_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    response.headers["X-Request-ID"] = req_id
    if remaining_hdr is not None:
        response.headers["X-RateLimit-Remaining"] = remaining_hdr

    if settings.log_json_requests:
        logger.info(
            json.dumps(
                {
                    "request_id": req_id,
                    "method": request.method,
                    "path": path,
                    "status": response.status_code,
                    "duration_ms": dur_ms,
                    "client_ip": client_ip,
                },
                ensure_ascii=False,
            )
        )
    return response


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
    file: Annotated[UploadFile, File()],
    event_date: Annotated[str, Form()] = "2026-05-10",
    mask_pii: Annotated[bool, Form()] = True,
    use_llm: Annotated[bool, Form()] = True,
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
