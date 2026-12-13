"""Kiểm thử chất lượng & chống rò rỉ Bộ Benchmark Chấm dứt HĐLĐ (Phase 2 — P2.6 & P2.7)."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_benchmark import DEV_QUOTAS, TOTAL_QUOTAS, audit_items, load_legal_units
from validate_data import SCHEMA_MAP, validate_jsonl

DEV_PATH = PROJECT_ROOT / "data" / "benchmark" / "dev.jsonl"
TEST_PATH = PROJECT_ROOT / "data" / "benchmark" / "test.jsonl"


def _load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_benchmark_schema_validation() -> None:
    dev_cnt, dev_errs = validate_jsonl(DEV_PATH, SCHEMA_MAP["benchmark"])
    test_cnt, test_errs = validate_jsonl(TEST_PATH, SCHEMA_MAP["benchmark"])
    assert dev_cnt == 50, f"dev.jsonl phải có 50 câu, thực tế {dev_cnt}"
    assert test_cnt == 150, f"test.jsonl phải có 150 câu, thực tế {test_cnt}"
    assert dev_errs == [], f"Lỗi schema dev.jsonl: {dev_errs[:5]}"
    assert test_errs == [], f"Lỗi schema test.jsonl: {test_errs[:5]}"


def test_benchmark_stratification_and_zero_leakage() -> None:
    dev_items = _load_jsonl(DEV_PATH)
    test_items = _load_jsonl(TEST_PATH)

    # Không trùng ID hoặc query giữa dev và test
    dev_ids = {x["id"] for x in dev_items}
    test_ids = {x["id"] for x in test_items}
    assert dev_ids.isdisjoint(test_ids), "Rò rỉ ID giữa dev.jsonl và test.jsonl"

    dev_qs = {" ".join(x["query"].lower().split()) for x in dev_items}
    test_qs = {" ".join(x["query"].lower().split()) for x in test_items}
    assert dev_qs.isdisjoint(test_qs), "Rò rỉ nội dung câu hỏi giữa dev và test"

    assert all(x["split"] == "dev" for x in dev_items)
    assert all(x["split"] == "test" for x in test_items)

    # Kiểm tra đúng chỉ tiêu phân tầng từng nhóm
    dev_cats = Counter(x["category"] for x in dev_items)
    test_cats = Counter(x["category"] for x in test_items)
    for cat, total in TOTAL_QUOTAS.items():
        assert dev_cats[cat] == DEV_QUOTAS[cat]
        assert test_cats[cat] == total - DEV_QUOTAS[cat]

    # Kiểm tra cân bằng câu thiếu dữ kiện ở cả dev và test
    dev_under = sum(1 for x in dev_items if x["is_underspecified"])
    test_under = sum(1 for x in test_items if x["is_underspecified"])
    assert dev_under == 5
    assert test_under == 13


def test_benchmark_100_percent_citation_and_temporal_validity() -> None:
    unit_map = load_legal_units()
    all_items = _load_jsonl(DEV_PATH) + _load_jsonl(TEST_PATH)
    errors = audit_items(all_items, unit_map)
    assert errors == [], f"Phát hiện lỗi trích dẫn/thời gian: {errors[:10]}"
