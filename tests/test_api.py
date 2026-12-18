"""Unit & Integration tests cho FastAPI Backend (Phase 6 — P6.1)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from ct_legalrag.api.main import app

client = TestClient(app)


def test_api_health_and_metadata() -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["corpus_units"] >= 7000
    assert data["ontology_events"] >= 19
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


def test_overtime_coercion_and_dismissal_threat_legal_accuracy() -> None:
    """Kiểm chứng tình huống thực tế: ép làm thêm 4h/ngày suốt 1 tháng + đe dọa sa thải -> ILLEGAL, đúng Điều 107/108/125, không nhầm Điều 37."""
    resp = client.post(
        "/api/v1/query",
        json={
            "query": (
                "Tình huống: Công ty A yêu cầu nhân viên B làm thêm 4 giờ mỗi ngày sau giờ hành chính "
                "trong suốt một tháng để kịp tiến độ dự án. Tuy nhiên, B không đồng ý làm thêm và bị công ty "
                "đe dọa sa thải nếu từ chối. Câu hỏi: Công ty A có quyền ép buộc nhân viên B làm thêm giờ và "
                "sa thải B vì lý do từ chối làm thêm hay không? Vì sao?"
            ),
            "event_date": "2026-05-10",
            "use_llm": False,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["predicted_verdict"] == "ILLEGAL"
    assert "overtime_work" in data["legal_events"]
    assert "disciplinary_dismissal" in data["legal_events"]
    cited_ids = [c["unit_id"] for c in data["citations"]]
    assert any("Art107" in u for u in cited_ids)
    assert any("Art108" in u for u in cited_ids)
    assert any("Art125" in u for u in cited_ids)
    # Không được nhầm Điều 37 (đơn phương chấm dứt) vào kỷ luật sa thải!
    assert not any("Art37" in u for u in cited_ids)
    # Câu hỏi làm rõ phải đánh đúng ngoại lệ Điều 108, không hỏi lan man sang mang thai/Điều 37
    assert any("108" in q for q in data["missing_info_questions"])
    assert not any("Điều 37" in q for q in data["missing_info_questions"])


def test_disciplinary_procedure_separates_art122_and_nd145_art70() -> None:
    """Đảm bảo tách bạch Khoản 1 Điều 122 BLLĐ (nguyên tắc) và Khoản 2 Điều 70 NĐ 145/2020 (báo trước 5 ngày làm việc)."""
    resp = client.post(
        "/api/v1/query",
        json={
            "query": "Trình tự, thủ tục và thời hạn báo trước cuộc họp xử lý kỷ luật sa thải người lao động được quy định như thế nào?",
            "event_date": "2026-05-10",
            "use_llm": False,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    cond_map = {c["condition_id"]: c for c in data["conditions"]}
    assert "C_DISCIPLINARY_PROCEDURE" in cond_map
    assert "C_DISCIPLINARY_MEETING_PROCEDURE" in cond_map
    assert "5 ngày" not in cond_map["C_DISCIPLINARY_PROCEDURE"]["description"]
    assert cond_map["C_DISCIPLINARY_MEETING_PROCEDURE"]["citation"] is not None
    assert "145-2020-ND-CP:v2021:Art70" in cond_map["C_DISCIPLINARY_MEETING_PROCEDURE"]["citation"]
    assert not any(e["exception_id"] == "E_MATERNITY_AND_CHILD_UNDER_12M" for e in data["exceptions"])


def test_live_llm_mode_contract(monkeypatch) -> None:
    """Đảm bảo đường gọi live_llm (Gemini / Groq / Qwen3) hoạt động trơn tru không bị fallback im lặng."""
    from ct_legalrag.api import main as api_main
    from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient

    svc = api_main.get_service()
    monkeypatch.setattr(svc, "_check_llm_reachable", lambda: True)
    monkeypatch.setattr(
        UnifiedKaggleAIClient,
        "chat_json",
        lambda self, sys_p, usr_p, **kw: {
            "parsed": {
                "preliminary_verdict": "ILLEGAL",
                "cited_unit_ids": ["45-2019-QH14:v2021:Art107:Cl2:Pta", "45-2019-QH14:v2021:Art125"],
                "checked_conditions": [
                    {
                        "condition_id": "C_OVERTIME_CONSENT",
                        "status": "VIOLATED",
                        "citation": "45-2019-QH14:v2021:Art107:Cl2:Pta",
                        "rationale": "Thiếu sự đồng ý tự nguyện của NLĐ khi làm thêm giờ.",
                    }
                ],
                "checked_exceptions": [],
                "missing_info_questions": ["Công ty có thuộc trường hợp đặc biệt tại Điều 108 không?"],
                "answer_text": "Công ty A không được ép buộc làm thêm giờ và không được sa thải B vì từ chối làm thêm.",
            },
            "raw_text": "{}",
            "prompt_tokens": 100,
            "completion_tokens": 50,
        },
    )

    resp = client.post(
        "/api/v1/query",
        json={
            "query": "Công ty ép nhân viên làm thêm 4 giờ mỗi ngày suốt 1 tháng và dọa sa thải nếu từ chối có đúng luật không?",
            "event_date": "2026-05-10",
            "use_llm": True,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["mode"] == "live_llm"
    assert data["predicted_verdict"] == "ILLEGAL"
    assert "không được ép buộc" in data["answer_text"]


def test_llm_client_auto_fallback_on_429(monkeypatch) -> None:
    """Đảm bảo khi model chính chạm 429 rate-limit, client tự xoay sang model dự phòng trong LLM_FALLBACK_MODELS."""
    from ct_legalrag.config import Settings
    from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient

    cfg = Settings(
        llm_base_url="https://generativelanguage.googleapis.com/v1beta/openai",
        llm_api_key="dummy-key",
        llm_model="gemini-3.5-flash-lite",
        llm_fallback_models="gemini-3.1-flash-lite,gemma-4-31b-it",
    )
    ai = UnifiedKaggleAIClient(cfg)
    called: list[str] = []

    def fake_single(model_name, *args, **kwargs):
        called.append(model_name)
        if model_name == "gemini-3.5-flash-lite":
            raise RuntimeError("Error code: 429 - RESOURCE_EXHAUSTED")
        return {
            "parsed": {"preliminary_verdict": "LEGAL"},
            "raw_text": '{"preliminary_verdict":"LEGAL"}',
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "model_used": model_name,
        }

    monkeypatch.setattr(ai, "_call_single_model", fake_single)
    out = ai.chat_json("sys", "usr")
    assert called == ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
    assert out["model_used"] == "gemini-3.1-flash-lite"
    assert out["parsed"]["preliminary_verdict"] == "LEGAL"


def test_phase7_corpus_v2_minimum_wage_sanctions_and_dispute_resolution() -> None:
    """Kiểm chứng Corpus v2 (P7.3–P7.4): so sánh lương tối thiểu 2025 vs 2026, xử phạt VPHC NĐ 12/2022 & thời hiệu khởi kiện."""
    # 1. So sánh lương tối thiểu vùng 2025 (NĐ 74/2024) vs 2026 (NĐ 293/2025)
    r_mw = client.post(
        "/api/v1/query",
        json={
            "query": "So sánh mức lương tối thiểu vùng giữa năm 2025 (Nghị định 74/2024/NĐ-CP) và năm 2026 (Nghị định 293/2025/NĐ-CP)?",
            "use_llm": False,
        },
    )
    assert r_mw.status_code == 200
    d_mw = r_mw.json()
    assert "minimum_wage_compliance" in d_mw["legal_events"]
    assert d_mw["comparison_date"] is not None
    mw_docs = {c["doc_code"] for c in d_mw["citations"]}
    assert "293-2025-ND-CP" in mw_docs

    # 2. Cấm phạt tiền / trừ lương thay kỷ luật (Điều 127 BLLĐ) + Xử phạt hành chính (NĐ 12/2022)
    r_pen = client.post(
        "/api/v1/query",
        json={
            "query": "Công ty phạt tiền, trừ lương nhân viên đi làm muộn và bị thanh tra xử phạt vi phạm hành chính bao nhiêu theo Nghị định 12/2022?",
            "event_date": "2026-05-10",
            "use_llm": False,
        },
    )
    assert r_pen.status_code == 200
    d_pen = r_pen.json()
    assert "labor_discipline_other" in d_pen["legal_events"] or "administrative_sanctions" in d_pen["legal_events"]
    pen_uids = [c["unit_id"] for c in d_pen["citations"]]
    assert any("12-2022-ND-CP" in u or "Art127" in u for u in pen_uids)

    # 3. Thời hiệu khởi kiện & hòa giải tranh chấp lao động (Điều 188, 190 BLLĐ)
    r_disp = client.post(
        "/api/v1/query",
        json={
            "query": "Thời hiệu yêu cầu hòa giải viên lao động và thời hiệu khởi kiện tại Tòa án khi bị sa thải trái pháp luật là bao lâu?",
            "event_date": "2026-05-10",
            "use_llm": False,
        },
    )
    assert r_disp.status_code == 200
    d_disp = r_disp.json()
    assert "labor_dispute_resolution" in d_disp["legal_events"]
    disp_uids = [c["unit_id"] for c in d_disp["citations"]]
    assert any("Art190" in u or "Art188" in u for u in disp_uids)

    # 4. Kho văn bản liệt kê đủ 13+ văn bản (gồm Luật BHXH 2024, NĐ 293/2025, NĐ 12/2022, Luật ATVSLĐ, Luật Công đoàn 2024)
    docs = client.get("/api/v1/documents").json()
    doc_codes = {d["doc_code"] for d in docs}
    assert {"41-2024-QH15", "12-2022-ND-CP", "74-2024-ND-CP", "293-2025-ND-CP", "84-2015-QH13", "50-2024-QH15", "158-2025-ND-CP"} <= doc_codes
