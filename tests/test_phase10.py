"""Unit & Integration tests cho toàn bộ Phase 10 (P10.1–P10.4):
- P10.1: Script tính Cohen's Kappa, Spearman rho và giải mù phiếu chấm Human Eval
- P10.2: Bộ kiểm thử Ngoài phân phối OOD-50 (Schema, hiệu lực thời gian, không rò rỉ dev/test)
- P10.3: Công cụ theo dõi cập nhật & chuyển tiếp phiên bản văn bản pháp luật
- P10.4: Rate-limiting, Structured Request ID, Docker Production & CI YAML validation
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_benchmark import audit_items, load_legal_units
from check_legal_updates import audit_temporal_corpus, build_version_transition
from compute_human_eval import (
    compute_cohens_kappa,
    compute_spearman,
    evaluate_human_sheets,
)
from validate_data import SCHEMA_MAP, validate_jsonl

from ct_legalrag.api import main as api_main


def test_p10_1_human_eval_kappa_spearman_and_blind_decoding(tmp_path: Path) -> None:
    """P10.1: Kiểm chứng công thức Cohen's Kappa, Spearman rho & giải mã chính xác A/B -> M4/M5."""
    kap_perfect = compute_cohens_kappa(["M5", "M5", "M4", "Tie"], ["M5", "M5", "M4", "Tie"])
    assert kap_perfect["kappa"] == 1.0
    assert kap_perfect["agreement"] == 1.0

    kap_partial = compute_cohens_kappa(
        ["M5", "M5", "M5", "M4", "Tie", "M4"],
        ["M5", "M5", "M4", "M4", "Tie", "M5"],
    )
    assert 0.0 < float(kap_partial["kappa"]) < 1.0

    rho = compute_spearman([1.0, 2.0, 3.0, 4.0, 5.0], [0.2, 0.4, 0.6, 0.8, 1.0])
    assert rho is not None and rho > 0.999

    preds_file = tmp_path / "m5_preds.jsonl"
    preds_file.write_text(
        "\n".join(
            [
                json.dumps({"id": "Q1", "metrics": {"condition_coverage": 1.0, "answer_accuracy": 1.0}}),
                json.dumps({"id": "Q2", "metrics": {"condition_coverage": 0.5, "answer_accuracy": 0.5}}),
                json.dumps({"id": "Q3", "metrics": {"condition_coverage": 0.0, "answer_accuracy": 0.0}}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    sample = [
        {"id": "Q1", "blind_order": "A=M4|B=M5"},
        {"id": "Q2", "blind_order": "A=M5|B=M4"},
        {"id": "Q3", "blind_order": "A=M4|B=M5"},
    ]
    r1 = [
        {
            "id": "Q1",
            "A_legal_correctness_1_5": "3",
            "A_condition_completeness_1_5": "2",
            "A_clarity_1_5": "3",
            "B_legal_correctness_1_5": "5",
            "B_condition_completeness_1_5": "5",
            "B_clarity_1_5": "5",
            "preferred_A_or_B_or_Tie": "B",
        },
        {
            "id": "Q2",
            "A_legal_correctness_1_5": "4",
            "A_condition_completeness_1_5": "3",
            "A_clarity_1_5": "4",
            "B_legal_correctness_1_5": "2",
            "B_condition_completeness_1_5": "2",
            "B_clarity_1_5": "2",
            "preferred_A_or_B_or_Tie": "A",
        },
        {
            "id": "Q3",
            "A_legal_correctness_1_5": "4",
            "A_condition_completeness_1_5": "4",
            "A_clarity_1_5": "4",
            "B_legal_correctness_1_5": "2",
            "B_condition_completeness_1_5": "1",
            "B_clarity_1_5": "2",
            "preferred_A_or_B_or_Tie": "A",
        },
    ]
    out = evaluate_human_sheets(r1, r1, sample_rows=sample, m5_preds_path=preds_file)
    assert out["rater1_scored"] == 3
    assert out["m5_means"]["legal"] == round((5 + 4 + 2) / 3, 3)
    assert out["m4_means"]["legal"] == round((3 + 2 + 4) / 3, 3)
    assert out["preference_counts"] == {"M5": 4, "M4": 2, "Tie": 0}
    assert out["inter_rater_kappa"]["kappa"] == 1.0
    assert out["spearman_condition_coverage"] is not None and out["spearman_condition_coverage"] > 0.99


def test_p10_2_ood50_benchmark_integrity_and_zero_leakage() -> None:
    """P10.2: Kiểm chứng bộ OOD-50 hợp lệ 100% Schema, thời hiệu và tách rời tuyệt đối khỏi dev/test."""
    ood_path = PROJECT_ROOT / "data" / "benchmark" / "ood_50.jsonl"
    dev_path = PROJECT_ROOT / "data" / "benchmark" / "dev.jsonl"
    test_path = PROJECT_ROOT / "data" / "benchmark" / "test.jsonl"

    cnt, errs = validate_jsonl(ood_path, SCHEMA_MAP["benchmark"])
    assert cnt == 50
    assert errs == []

    ood_items = [json.loads(ln) for ln in ood_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert all(it["split"] == "ood" for it in ood_items)

    unit_map = load_legal_units()
    audit_errs = audit_items(ood_items, unit_map, check_quotas=False)
    assert audit_errs == []

    legacy = [
        json.loads(ln)
        for p in (dev_path, test_path)
        for ln in p.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    assert {x["id"] for x in ood_items}.isdisjoint({x["id"] for x in legacy})
    assert {" ".join(x["query"].lower().split()) for x in ood_items}.isdisjoint(
        {" ".join(x["query"].lower().split()) for x in legacy}
    )


def test_p10_3_legal_update_watcher_and_version_transition() -> None:
    """P10.3: Kiểm tra tính toàn vẹn thời gian toàn kho Corpus v2 & đóng mở phiên bản v2027-01."""
    audit = audit_temporal_corpus()
    assert audit["issues"] == []
    assert audit["total_units"] >= 7200
    assert audit["temporal_edges"] >= 20

    sample_old = {
        "unit_id": "45-2019-QH14:v2021:Art107",
        "doc_code": "45-2019-QH14",
        "version_tag": "v2021",
        "effective_from": "2021-01-01",
        "effective_to": None,
        "status": "active",
        "context_header": "Bộ luật Lao động 2019 (45-2019-QH14, v2021, hiệu lực từ 2021-01-01)",
        "text": "Nội dung cũ Điều 107",
    }
    plan = build_version_transition(
        sample_old,
        new_version_tag="v2027-01",
        effective_from="2027-01-01",
        amending_doc_code="99-2026-QH15",
        new_text="Nội dung sửa đổi Điều 107 từ 2027",
    )
    assert plan["updated_old_unit"]["effective_to"] == "2026-12-31"
    assert plan["updated_old_unit"]["status"] == "amended"
    assert plan["new_unit"]["unit_id"] == "45-2019-QH14:v2027-01:Art107"
    assert plan["new_unit"]["effective_from"] == "2027-01-01"
    assert plan["new_unit"]["effective_to"] is None
    assert plan["new_unit"]["amending_doc_code"] == "99-2026-QH15"
    assert plan["relation"]["type"] == "AMENDS"
    assert plan["relation"]["source_id"] == "45-2019-QH14:v2027-01:Art107"
    assert plan["relation"]["target_id"] == "45-2019-QH14:v2021:Art107"


def test_p10_4_rate_limit_request_id_and_devops_configs() -> None:
    """P10.4: Kiểm chứng middleware Rate-Limiting (HTTP 429), X-Request-ID và cú pháp Docker/CI YAML."""
    # 1. Xác minh cấu hình YAML hợp lệ
    prod_compose = yaml.safe_load((PROJECT_ROOT / "docker-compose.prod.yml").read_text(encoding="utf-8"))
    assert {"qdrant", "neo4j", "backend", "frontend"} <= set(prod_compose["services"].keys())
    ci_yaml = yaml.safe_load((PROJECT_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    assert {"backend", "frontend"} <= set(ci_yaml["jobs"].keys())
    assert (PROJECT_ROOT / "Dockerfile.backend").exists()
    assert (PROJECT_ROOT / "Dockerfile.frontend").exists()
    assert (PROJECT_ROOT / "frontend" / "nginx.conf").exists()

    # 2. Kiểm thử Rate Limiter qua HTTP middleware
    old_limiter = api_main.app.state.rate_limiter
    test_limiter = api_main.SlidingWindowRateLimiter(max_rpm=2, enabled=True)
    api_main.app.state.rate_limiter = test_limiter
    client = TestClient(api_main.app)
    try:
        payload = {"query": "Thời gian thử việc tối đa bao lâu?", "event_date": "2026-05-10", "use_llm": False}
        r1 = client.post("/api/v1/query", json=payload)
        r2 = client.post("/api/v1/query", json=payload)
        r3 = client.post("/api/v1/query", json=payload)
        assert r1.status_code == 200
        assert "X-Request-ID" in r1.headers
        assert r1.headers.get("X-RateLimit-Remaining") == "1"
        assert r2.status_code == 200
        assert r2.headers.get("X-RateLimit-Remaining") == "0"
        assert r3.status_code == 429
        assert "retry_after_sec" in r3.json()
        # Endpoint GET /health không bị chặn bởi rate limit
        assert client.get("/api/v1/health").status_code == 200
    finally:
        api_main.app.state.rate_limiter = old_limiter
