"""Ứng dụng FastAPI cho CT-LegalRAG Demo & Verification UI (Phase 6 — P6.1).

Chạy local:
    uv run uvicorn ct_legalrag.api.main:app --reload --port 8000
Swagger docs:
    http://localhost:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ct_legalrag.api.schemas import (
    ArticleDetailResponse,
    ArticleSearchResponse,
    BenchmarkResultsResponse,
    DemoScenarioItem,
    DocumentSummaryItem,
    HealthResponse,
    QueryRequest,
    QueryResponse,
)
from ct_legalrag.api.service import DEMO_SCENARIOS, get_service

app = FastAPI(
    title="CT-LegalRAG API — Vietnamese Labor Law QA",
    description=(
        "REST API cho hệ thống Hỏi đáp Pháp luật Lao động Việt Nam có nhận thức điều kiện, "
        "ngoại lệ và hiệu lực văn bản theo thời gian (Condition-aware Temporal Legal RAG)."
    ),
    version="1.0.0",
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
