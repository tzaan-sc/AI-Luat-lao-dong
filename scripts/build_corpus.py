"""Chạy pipeline P2.2 & P2.3: parse 7 văn bản luật gốc -> `legal_units.jsonl` & `legal_relations.jsonl`.

Cách chạy:
    uv run python scripts/build_corpus.py --units-only
    uv run python scripts/build_corpus.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ct_legalrag.ingestion.parser import (
    PROCESSED_DIR,
    RAW_DIR,
    build_all_legal_units,
    write_legal_units_jsonl,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Temporal Legal Corpus & Relations (P2.2-P2.3)")
    parser.add_argument("--units-only", action="store_true", help="Chỉ chạy P2.2 sinh legal_units.jsonl")
    args = parser.parse_args()

    units, stats = build_all_legal_units(RAW_DIR)
    units_path = PROCESSED_DIR / "legal_units.jsonl"
    write_legal_units_jsonl(units, units_path)

    print("=== [P2.2] THỐNG KÊ CORPUS ĐÃ PARSE (legal_units.jsonl) ===")
    for doc_code, info in stats["by_doc"].items():
        print(
            f"  - {doc_code:16s}: {info['articles']:3d} Điều | "
            f"{info['clauses']:4d} Khoản | {info['points']:4d} Điểm | "
            f"Tổng = {info['total_units']:4d} đơn vị"
        )
    print(f"  - Phiên bản sửa đổi 2026 từ 18/VBHN-VPQH: +{stats['amended_versions_added']} đơn vị")
    print(f"[OK] Tổng cộng {stats['total_units']:,} LegalUnit đã lưu -> {units_path}")

    if not args.units_only:
        from ct_legalrag.ingestion.relations import build_and_save_relations

        rel_stats = build_and_save_relations(units)
        print("\n=== [P2.3] THỐNG KÊ QUAN HỆ & ONTOLOGY (legal_relations.jsonl) ===")
        print(json.dumps(rel_stats, ensure_ascii=False, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
