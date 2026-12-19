"""Tổng hợp, kiểm định 100% trích dẫn & hiệu lực thời gian, và chia Stratified Dev/Test (P2.6–P2.7).

Cách chạy:
    uv run python scripts/build_benchmark.py
"""

from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from benchmark_data.q1_lookup import Q1_LOOKUP_ITEMS
from benchmark_data.q2_condition import Q2_CONDITION_ITEMS
from benchmark_data.q3_exception import Q3_EXCEPTION_ITEMS
from benchmark_data.q4_multihop import Q4_MULTIHOP_ITEMS
from benchmark_data.q5_temporal import Q5_TEMPORAL_ITEMS
from benchmark_data.q6_compare import Q6_COMPARE_ITEMS

UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
BENCH_DIR = PROJECT_ROOT / "data" / "benchmark"
DEV_PATH = BENCH_DIR / "dev.jsonl"
TEST_PATH = BENCH_DIR / "test.jsonl"

RANDOM_SEED = 42

# Chỉ tiêu phân bổ cố định theo phase_2_du_lieu_va_benchmark.md
DEV_QUOTAS: dict[str, int] = {
    "Q1_lookup": 6,
    "Q2_condition": 10,
    "Q3_exception": 10,
    "Q4_multihop": 11,
    "Q5_temporal": 7,
    "Q6_compare": 6,
}

TOTAL_QUOTAS: dict[str, int] = {
    "Q1_lookup": 24,
    "Q2_condition": 40,
    "Q3_exception": 40,
    "Q4_multihop": 44,
    "Q5_temporal": 30,
    "Q6_compare": 22,
}


def load_legal_units(path: Path = UNITS_PATH) -> dict[str, dict[str, Any]]:
    units: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        u = json.loads(line)
        units[u["unit_id"]] = u
    return units


def is_valid_at(unit: dict[str, Any], date_str: str) -> bool:
    eff_from = unit["effective_from"]
    eff_to = unit["effective_to"]
    return eff_from <= date_str and (eff_to is None or eff_to >= date_str)


def collect_all_items() -> list[dict[str, Any]]:
    return (
        Q1_LOOKUP_ITEMS
        + Q2_CONDITION_ITEMS
        + Q3_EXCEPTION_ITEMS
        + Q4_MULTIHOP_ITEMS
        + Q5_TEMPORAL_ITEMS
        + Q6_COMPARE_ITEMS
    )


def audit_items(
    items: list[dict[str, Any]],
    unit_map: dict[str, dict[str, Any]],
    *,
    check_quotas: bool = True,
) -> list[str]:
    """Kiểm định 100% tính tồn tại của unit_id, tính hợp lệ thời gian, và tính nhất quán nhãn."""
    errors: list[str] = []

    # 1. Kiểm tra số lượng & trùng lặp ID / Query
    if check_quotas:
        cat_counts = Counter(it["category"] for it in items)
        for cat, expected in TOTAL_QUOTAS.items():
            if cat_counts[cat] != expected:
                errors.append(f"Category {cat}: kỳ vọng {expected}, thực tế {cat_counts[cat]}")

    seen_ids: set[str] = set()
    seen_queries: set[str] = set()

    for it in items:
        iid = it["id"]
        if iid in seen_ids:
            errors.append(f"Trùng ID: {iid}")
        seen_ids.add(iid)

        q_norm = " ".join(it["query"].lower().split())
        if q_norm in seen_queries:
            errors.append(f"Trùng nội dung câu hỏi tại {iid}")
        seen_queries.add(q_norm)

        ev_date = it["event_date"]
        cmp_date = it.get("comparison_date")
        is_cmp = it["category"] == "Q6_compare"

        if is_cmp and not cmp_date:
            errors.append(f"{iid}: Q6_compare bắt buộc phải có comparison_date")
        if not is_cmp and cmp_date is not None:
            errors.append(f"{iid}: Chỉ Q6_compare mới có comparison_date")

        # 2. Kiểm tra toàn bộ trích dẫn (gold_citations + supporting_citation)
        all_cits = list(it["gold_citations"])
        for cond in it.get("required_conditions", []):
            if cond.get("supporting_citation"):
                all_cits.append(cond["supporting_citation"])
        for exc in it.get("applicable_exceptions", []):
            if exc.get("supporting_citation"):
                all_cits.append(exc["supporting_citation"])

        for uid in all_cits:
            if uid not in unit_map:
                errors.append(f"{iid}: unit_id không tồn tại trong legal_units.jsonl -> {uid}")
                continue
            unit = unit_map[uid]
            if is_cmp:
                ok_ev = is_valid_at(unit, ev_date)
                ok_cmp = is_valid_at(unit, cmp_date) if cmp_date else False
                if not (ok_ev or ok_cmp):
                    errors.append(
                        f"{iid}: {uid} [{unit['effective_from']}..{unit['effective_to']}] "
                        f"không hợp lệ tại cả {ev_date} và {cmp_date}"
                    )
            else:
                if not is_valid_at(unit, ev_date):
                    errors.append(
                        f"{iid}: {uid} [{unit['effective_from']}..{unit['effective_to']}] "
                        f"KHÔNG có hiệu lực tại event_date={ev_date}"
                    )

        # Với Q6_compare: gold_citations phải bao phủ cả 2 mốc thời gian
        if is_cmp and cmp_date:
            valid_cits = [unit_map[u] for u in it["gold_citations"] if u in unit_map]
            has_ev = any(is_valid_at(u, ev_date) for u in valid_cits)
            has_cmp = any(is_valid_at(u, cmp_date) for u in valid_cits)
            if not (has_ev and has_cmp):
                errors.append(
                    f"{iid}: Q6_compare gold_citations chưa bao phủ đủ cả 2 mốc "
                    f"({ev_date}: {has_ev}, {cmp_date}: {has_cmp})"
                )

        # 3. Kiểm tra nhất quán câu hỏi thiếu dữ kiện
        if it["is_underspecified"]:
            if it["gold_verdict"] != "CONDITIONAL_NEED_INFO":
                errors.append(
                    f"{iid}: is_underspecified=True nhưng gold_verdict={it['gold_verdict']}"
                )
            statuses = [c["expected_status"] for c in it.get("required_conditions", [])] + [
                e["expected_status"] for e in it.get("applicable_exceptions", [])
            ]
            if "MISSING_INFO" not in statuses:
                errors.append(
                    f"{iid}: is_underspecified=True nhưng không có mục nào ở trạng thái MISSING_INFO"
                )

    return errors


def stratified_split(
    items: list[dict[str, Any]], seed: int = RANDOM_SEED
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Chia phân tầng cố định theo category (và tỷ lệ underspecified trong Q4) với seed=42."""
    rng = random.Random(seed)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in items:
        by_cat[it["category"]].append(dict(it))

    dev_items: list[dict[str, Any]] = []
    test_items: list[dict[str, Any]] = []

    for cat in sorted(DEV_QUOTAS.keys()):
        group = by_cat[cat]
        dev_target = DEV_QUOTAS[cat]

        if cat == "Q4_multihop":
            # Bảo đảm chia đều tỷ lệ ~25% cho cả nhóm đủ dữ kiện (26 -> 6 dev) và thiếu dữ kiện (18 -> 5 dev)
            under = [x for x in group if x["is_underspecified"]]
            full = [x for x in group if not x["is_underspecified"]]
            rng.shuffle(under)
            rng.shuffle(full)
            dev_sub = under[:5] + full[: (dev_target - 5)]
            test_sub = under[5:] + full[(dev_target - 5) :]
        else:
            rng.shuffle(group)
            dev_sub = group[:dev_target]
            test_sub = group[dev_target:]

        for x in dev_sub:
            x["split"] = "dev"
            dev_items.append(x)
        for x in test_sub:
            x["split"] = "test"
            test_items.append(x)

    dev_items.sort(key=lambda x: x["id"])
    test_items.sort(key=lambda x: x["id"])
    return dev_items, test_items


def write_jsonl(items: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for it in items:
            # Sắp xếp trường chuẩn theo benchmark_item_schema.json
            ordered = {
                "id": it["id"],
                "split": it["split"],
                "category": it["category"],
                "actor_role": it["actor_role"],
                "query": it["query"],
                "event_date": it["event_date"],
                "comparison_date": it["comparison_date"],
                "is_underspecified": it["is_underspecified"],
                "gold_verdict": it["gold_verdict"],
                "gold_citations": it["gold_citations"],
                "required_conditions": it["required_conditions"],
                "applicable_exceptions": it["applicable_exceptions"],
                "gold_answer_summary": it["gold_answer_summary"],
                "verification_notes": it["verification_notes"],
            }
            f.write(json.dumps(ordered, ensure_ascii=False) + "\n")


def main() -> int:
    unit_map = load_legal_units()
    all_items = collect_all_items()
    print(f"[INFO] Đã nạp {len(unit_map):,} LegalUnit và {len(all_items)} câu hỏi Benchmark.")

    errors = audit_items(all_items, unit_map)
    if errors:
        print(f"[FAIL] Phát hiện {len(errors)} lỗi kiểm định Benchmark:")
        for e in errors[:30]:
            print(f"  - {e}")
        return 1

    dev_items, test_items = stratified_split(all_items, seed=RANDOM_SEED)
    write_jsonl(dev_items, DEV_PATH)
    write_jsonl(test_items, TEST_PATH)

    print(f"[OK] Đã tạo {DEV_PATH.name} ({len(dev_items)} câu) và {TEST_PATH.name} ({len(test_items)} câu) với RANDOM_SEED={RANDOM_SEED}.")
    print("\n=== THỐNG KÊ PHÂN BỐ BỘ BENCHMARK (200 CÂU) ===")
    print(f"{'Category':16s} | {'Total':5s} | {'Dev':4s} | {'Test':4s}")
    print("-" * 40)
    dev_cat = Counter(x["category"] for x in dev_items)
    test_cat = Counter(x["category"] for x in test_items)
    for cat in TOTAL_QUOTAS:
        print(f"{cat:16s} | {dev_cat[cat] + test_cat[cat]:5d} | {dev_cat[cat]:4d} | {test_cat[cat]:4d}")
    print("-" * 40)
    print(f"{'TOTAL':16s} | {len(all_items):5d} | {len(dev_items):4d} | {len(test_items):4d}")

    print("\nPhân bố góc nhìn (actor_role):", dict(Counter(x["actor_role"] for x in all_items)))
    print("Phân bố kết luận (gold_verdict):", dict(Counter(x["gold_verdict"] for x in all_items)))
    print(
        "Câu thiếu dữ kiện (is_underspecified):",
        f"Tổng={sum(1 for x in all_items if x['is_underspecified'])} "
        f"(Dev={sum(1 for x in dev_items if x['is_underspecified'])}, "
        f"Test={sum(1 for x in test_items if x['is_underspecified'])})",
    )
    unique_cits = {u for x in all_items for u in x["gold_citations"]}
    print(f"Tổng số điều khoản duy nhất được trích dẫn trong gold_citations: {len(unique_cits)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
