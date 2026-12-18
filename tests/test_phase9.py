"""Unit & Integration tests cho toàn bộ Phase 9 (P9.1–P9.4):
- P9.1: Upload & thẩm định rủi ro hợp đồng/quyết định (.txt, .docx, validation)
- P9.2: Streaming SSE thời gian thực (`POST /api/v1/query/stream`)
- P9.3: Lưu trữ SQLite Sessions & Feedback (`GET/PUT/DELETE /api/v1/sessions`, `/api/v1/feedback`)
- P9.4: Lớp ẩn danh PII Shield cục bộ trước khi gửi Cloud LLM
"""

from __future__ import annotations

import io
import json
from pathlib import Path

from docx import Document
from fastapi.testclient import TestClient

from ct_legalrag.api import main as api_main
from ct_legalrag.api.storage import AppStateStore
from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient
from ct_legalrag.tools.pii_shield import mask_pii, unmask_pii

client = TestClient(api_main.app)


def test_pii_shield_masks_sensitive_data_and_preserves_legal_numbers() -> None:
    """P9.4: Che CCCD, SĐT, email, MST, STK, họ tên, tên công ty nhưng bảo toàn ngày tháng & số điều luật."""
    raw = (
        "Ngày 10/05/2026, nhân viên Nguyễn Văn Hùng (CCCD số 079095012345, SĐT 0912.345.678, "
        "email hung.nguyen@example.com, STK 19034567890123) làm việc tại Công ty TNHH Công nghệ Minh Long "
        "(MST 0312345678) với mức lương 15 triệu đồng bị yêu cầu làm thêm 4 giờ/ngày trái Điều 107 "
        "Bộ luật Lao động 45/2019/QH14."
    )
    res = mask_pii(raw)
    assert res.total_masked >= 6
    # Thông tin nhạy cảm không còn xuất hiện trong chuỗi gửi đi
    for secret in (
        "Nguyễn Văn Hùng",
        "079095012345",
        "0912.345.678",
        "hung.nguyen@example.com",
        "19034567890123",
        "0312345678",
        "Công ty TNHH Công nghệ Minh Long",
    ):
        assert secret not in res.masked_text

    # Thông số pháp lý quan trọng vẫn nguyên vẹn
    for legal_fact in ("10/05/2026", "15 triệu", "4 giờ/ngày", "Điều 107", "45/2019/QH14"):
        assert legal_fact in res.masked_text

    # Khôi phục nguyên vẹn 100%
    restored = unmask_pii(res.masked_text, res.mapping)
    assert restored == raw


def test_pii_shield_end_to_end_api_never_leaks_pii_to_llm(monkeypatch) -> None:
    """P9.4: Đảm bảo khi bật `mask_pii=True`, prompt gửi lên LLM KHÔNG chứa dữ liệu thật nhưng kết quả trả về khôi phục đầy đủ."""
    svc = api_main.get_service()
    monkeypatch.setattr(svc, "_check_llm_reachable", lambda: True)
    captured_prompts: list[str] = []

    def _fake_chat(self, sys_p, usr_p, **kw):
        captured_prompts.append(usr_p)
        return {
            "parsed": {
                "preliminary_verdict": "ILLEGAL",
                "cited_unit_ids": ["45-2019-QH14:v2021:Art107:Cl2:Pta", "45-2019-QH14:v2021:Art125"],
                "checked_conditions": [],
                "checked_exceptions": [],
                "missing_info_questions": [],
                "answer_text": "Yêu cầu đối với [HO_TEN_1] (email [EMAIL_1]) là trái quy định Điều 107 BLLĐ 2019.",
            },
            "raw_text": "{}",
            "prompt_tokens": 50,
            "completion_tokens": 30,
            "model_used": "gemini-3.5-flash-lite",
        }

    monkeypatch.setattr(UnifiedKaggleAIClient, "chat_json", _fake_chat)
    resp = client.post(
        "/api/v1/query",
        json={
            "query": (
                "Ngày 10/05/2026, anh Trần Minh Quân (CCCD 001098765432, email quan.tran@corp.vn, "
                "SĐT 0987654321) bị ép làm thêm 4 giờ mỗi ngày suốt 1 tháng và dọa sa thải có đúng luật không?"
            ),
            "event_date": "2026-05-10",
            "mask_pii": True,
            "use_llm": True,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["pii_masked_count"] >= 4
    assert len(captured_prompts) == 1
    # LLM tuyệt đối không nhìn thấy PII gốc
    for secret in ("Trần Minh Quân", "001098765432", "quan.tran@corp.vn", "0987654321"):
        assert secret not in captured_prompts[0]
    # Người dùng nhận lại tên & email đã khôi phục sạch sẽ
    assert "Trần Minh Quân" in data["answer_text"]
    assert "quan.tran@corp.vn" in data["answer_text"]


def test_document_analyzer_detects_illegal_clauses_in_docx_and_rejects_bad_ext() -> None:
    """P9.1: Tải lên tệp DOCX hợp đồng chứa nhiều điều khoản trái BLLĐ 2019–2026 và NĐ 293/2025."""
    doc = Document()
    doc.add_heading("HỢP ĐỒNG LAO ĐỘNG XÁC ĐỊNH THỜI HẠN 24 THÁNG", level=1)
    doc.add_paragraph("Địa điểm làm việc: Quận 1, TP. HCM (Vùng I).")
    doc.add_paragraph("Điều 1: Thời gian thử việc 90 ngày với mức lương thử việc 75% lương chính thức.")
    doc.add_paragraph("Điều 2: Mức lương cơ bản: 4.500.000 đồng/tháng. Không đóng BHXH bắt buộc, gộp tiền BHXH vào lương.")
    doc.add_paragraph("Điều 3: Công ty giữ bản chính CCCD và bằng đại học của nhân viên để bảo đảm thực hiện hợp đồng.")
    doc.add_paragraph("Điều 4: Nhân viên đi làm muộn sẽ bị phạt tiền 200.000 đồng và bắt buộc phải làm thêm giờ khi công ty yêu cầu.")
    doc.add_paragraph("Điều 5: Nếu người lao động muốn nghỉ việc phải báo trước 60 ngày.")

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    resp = client.post(
        "/api/v1/documents/analyze",
        files={
            "file": (
                "hdld_mau_rui_ro.docx",
                buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"event_date": "2026-05-10", "mask_pii": "true", "use_llm": "false"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["file_type"] == "docx"
    assert data["overall_risk"] == "HIGH"
    fids = {f["finding_id"] for f in data["findings"]}
    assert {
        "R_HOLD_DOCS_OR_DEPOSIT",
        "R_PROBATION_DURATION_EXCEEDED",
        "R_PROBATION_SALARY_BELOW_85",
        "R_ILLEGAL_FINE_OR_SALARY_CUT",
        "R_OVERTIME_COERCION_OR_CAP",
        "R_BELOW_MINIMUM_WAGE",
        "R_EVADE_SOCIAL_INSURANCE",
        "R_EXCESSIVE_EMPLOYEE_NOTICE",
    } <= fids
    assert len(data["citations"]) >= 5
    assert any(c["doc_code"] == "293-2025-ND-CP" for c in data["citations"])

    # Từ chối định dạng file không hợp lệ
    bad = client.post(
        "/api/v1/documents/analyze",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
        data={"use_llm": "false"},
    )
    assert bad.status_code == 400


def test_sse_streaming_endpoint_emits_stages_tokens_and_done() -> None:
    """P9.2: Endpoint SSE `/api/v1/query/stream` phát đầy đủ stage 1..4, token chunks và done payload."""
    with client.stream(
        "POST",
        "/api/v1/query/stream",
        json={
            "query": "Ngày 10/05/2026, công ty ép nhân viên làm thêm 4 giờ mỗi ngày suốt 1 tháng và dọa sa thải có đúng luật không?",
            "event_date": "2026-05-10",
            "use_llm": False,
        },
    ) as resp:
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers.get("content-type", "")
        raw_text = "".join(resp.iter_text())

    events: list[tuple[str, dict]] = []
    for block in raw_text.strip().split("\n\n"):
        ev_name = ""
        ev_data = ""
        for ln in block.splitlines():
            if ln.startswith("event:"):
                ev_name = ln[6:].strip()
            elif ln.startswith("data:"):
                ev_data = ln[5:].strip()
        if ev_name and ev_data:
            events.append((ev_name, json.loads(ev_data)))

    stage_steps = [d["step"] for ev, d in events if ev == "stage"]
    assert stage_steps == [1, 2, 3, 4]
    token_chunks = [d["chunk"] for ev, d in events if ev == "token"]
    assert len(token_chunks) >= 1
    done_payloads = [d for ev, d in events if ev == "done"]
    assert len(done_payloads) == 1
    done = done_payloads[0]
    assert done["predicted_verdict"] == "ILLEGAL"
    assert "".join(token_chunks) == done["answer_text"]


def test_sqlite_sessions_and_feedback_crud_isolated(tmp_path: Path, monkeypatch) -> None:
    """P9.3: Kiểm chứng đầy đủ CRUD phiên SQLite và lưu/thống kê phản hồi 👍/👎 trên DB cô lập."""
    test_store = AppStateStore(db_path=tmp_path / "test_app_state.db")
    monkeypatch.setattr(api_main, "get_store", lambda: test_store)

    # 1. Lưu & tải phiên
    put_r = client.put(
        "/api/v1/sessions/sess_test_01",
        json={
            "id": "sess_test_01",
            "title": "Thẩm định làm thêm giờ",
            "pinned": True,
            "createdAt": 1790000000000,
            "updatedAt": 1790000010000,
            "messages": [{"id": "m1", "role": "user", "content": "Hỏi về Điều 107", "timestamp": "2026-05-10T08:00:00Z"}],
        },
    )
    assert put_r.status_code == 200
    assert put_r.json()["pinned"] is True

    lst_r = client.get("/api/v1/sessions")
    assert lst_r.status_code == 200
    assert len(lst_r.json()) == 1
    assert lst_r.json()[0]["title"] == "Thẩm định làm thêm giờ"

    # 2. Gửi phản hồi 👍 và 👎 kèm lý do
    fb1 = client.post(
        "/api/v1/feedback",
        json={
            "session_id": "sess_test_01",
            "message_id": "m2",
            "query_text": "Hỏi về Điều 107",
            "verdict": "ILLEGAL",
            "rating": "up",
        },
    )
    assert fb1.status_code == 200

    fb2 = client.post(
        "/api/v1/feedback",
        json={
            "session_id": "sess_test_01",
            "message_id": "m4",
            "query_text": "Hỏi về nghỉ phép",
            "verdict": "FACTUAL_EXPLANATION",
            "rating": "down",
            "reason": "Thiếu ngoại lệ bảo vệ",
        },
    )
    assert fb2.status_code == 200

    stats = client.get("/api/v1/feedback/stats").json()
    assert stats["total"] == 2
    assert stats["up_count"] == 1
    assert stats["down_count"] == 1
    assert stats["satisfaction_rate"] == 50.0
    assert stats["top_reasons"][0]["reason"] == "Thiếu ngoại lệ bảo vệ"

    # 3. Xóa phiên
    del_r = client.delete("/api/v1/sessions/sess_test_01")
    assert del_r.status_code == 200
    assert del_r.json()["deleted"] is True
    assert client.get("/api/v1/sessions").json() == []
