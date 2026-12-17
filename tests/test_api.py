"""Unit & Integration tests cho FastAPI Backend (Phase 6 — P6.1)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from ct_legalrag.api.main import app

client = TestClient(app)


def test_api_health_and_metadata() -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["corpus_units"] == 3976
    assert data["ontology_events"] == 9
    assert data["services"]["bm25"]["status"] == "ok"


def test_api_demo_scenarios_and_benchmark_results() -> None:
    r1 = client.get("/api/v1/demo-scenarios")
    assert r1.status_code == 200
    scenarios = r1.json()
    assert len(scenarios) == 3

    r2 = client.get("/api/v1/benchmark-results")
    assert r2.status_code == 200
    bench = r2.json()
    assert len(bench["main_table"]) == 5
    assert len(bench["ablation_table"]) == 6


def test_api_query_3_defense_scenarios_and_naive_comparison() -> None:
    # 1. Kịch bản ngoại lệ ẩn (nuôi con dưới 12 tháng -> ILLEGAL)
    r1 = client.post(
        "/api/v1/query",
        json={
            "query": "Ngày 10/05/2026, anh Quân ký hợp đồng 24 tháng, không đạt KPI, công ty báo trước 30 ngày để đơn phương chấm dứt nhưng anh Quân đang nuôi con 08 tháng tuổi. Công ty có hợp pháp không?",
            "actor_role": "employer",
            "event_date": "2026-05-10",
            "compare_naive": True,
            "use_llm": False,
        },
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["predicted_verdict"] == "ILLEGAL"
    assert any(e["exception_id"] == "E_MATERNITY_AND_CHILD_UNDER_12M" and e["status"] == "TRIGGERED_VIOLATED" for e in d1["exceptions"])
    assert d1["naive_comparison"] is not None
    assert len(d1["citations"]) >= 1

    # 2. Kịch bản so sánh 2 mốc thời gian (Luật 38/2013 vs Luật 74/2025 -> FACTUAL_EXPLANATION)
    r2 = client.post(
        "/api/v1/query",
        json={
            "query": "So sánh điều kiện loại trừ hưởng trợ cấp thất nghiệp giữa tháng 10/2025 (Luật 38/2013) và tháng 08/2026 (Luật 74/2025)?",
            "use_llm": False,
        },
    )
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["predicted_verdict"] == "FACTUAL_EXPLANATION"
    assert d2["comparison_date"] is not None

    # 3. Kịch bản thiếu dữ kiện (Missing-Info Gate -> CONDITIONAL_NEED_INFO)
    r3 = client.post(
        "/api/v1/query",
        json={
            "query": "Hôm qua công ty gửi thông báo báo trước 15 ngày rồi cho tôi nghỉ việc. Công ty làm như vậy có đúng luật không?",
            "event_date": "2026-05-10",
            "use_llm": False,
        },
    )
    assert r3.status_code == 200
    d3 = r3.json()
    assert d3["predicted_verdict"] == "CONDITIONAL_NEED_INFO"
    assert len(d3["missing_info_questions"]) >= 1


def test_api_article_detail_and_version_history() -> None:
    r = client.get("/api/v1/articles/45-2019-QH14:v2026-07:Art139:Cl1")
    assert r.status_code == 200
    data = r.json()
    assert data["doc_code"] == "45-2019-QH14"
    assert len(data["version_history"]) >= 2  # Có cả bản v2021 và v2026-07!

    r404 = client.get("/api/v1/articles/NON_EXISTENT:v1:Art999")
    assert r404.status_code == 404


def test_api_statute_library_and_multiturn_followup() -> None:
    docs = client.get("/api/v1/documents")
    assert docs.status_code == 200
    assert len(docs.json()) >= 6

    search = client.get("/api/v1/articles", params={"q": "thai sản con thứ hai", "event_date": "2026-08-01", "level": "all"})
    assert search.status_code == 200
    payload = search.json()
    assert payload["total"] >= 1
    assert any("Art139" in it["unit_id"] for it in payload["items"])

    # Hỏi đáp nối tiếp: lượt 1 mơ hồ -> lượt 2 bổ sung đang nuôi con 6 tháng tuổi -> ILLEGAL
    followup = client.post(
        "/api/v1/query",
        json={
            "query": "Tôi ký hợp đồng 24 tháng và hiện đang nuôi con 06 tháng tuổi.",
            "event_date": "2026-05-10",
            "conversation_history": [
                {"role": "user", "content": "Hôm qua công ty gửi thông báo báo trước 15 ngày rồi cho tôi nghỉ việc. Công ty làm như vậy có đúng luật không?"}
            ],
            "use_llm": False,
        },
    )
    assert followup.status_code == 200
    assert followup.json()["predicted_verdict"] == "ILLEGAL"
