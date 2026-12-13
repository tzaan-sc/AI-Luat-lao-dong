"""CLI nạp Temporal Legal Knowledge Graph vào Neo4j và chạy 4+1 bài kiểm chứng Cypher (P2.4).

Cách chạy:
    uv run python scripts/build_graph.py
    uv run python scripts/build_graph.py --verify-only
"""

from __future__ import annotations

import argparse
import json

from ct_legalrag.config import get_settings
from ct_legalrag.indexing.build_graph import (
    create_driver,
    load_graph_to_neo4j,
    verify_temporal_graph,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build & verify Neo4j Temporal Legal Graph (P2.4)"
    )
    parser.add_argument(
        "--verify-only", action="store_true", help="Chỉ chạy 4+1 Cypher kiểm chứng"
    )
    parser.add_argument(
        "--no-reset", action="store_true", help="Không xóa dữ liệu cũ trước khi MERGE"
    )
    args = parser.parse_args()

    settings = get_settings()
    driver = create_driver(settings)
    try:
        expected_nodes = None
        expected_edges = None
        if not args.verify_only:
            print(
                f"[INFO] Đang nạp Temporal Legal Graph vào {settings.neo4j_uri} "
                f"(db={settings.neo4j_database})..."
            )
            load_info = load_graph_to_neo4j(
                driver,
                database=settings.neo4j_database,
                reset=not args.no_reset,
            )
            expected_nodes = load_info["expected_nodes"]
            expected_edges = load_info["expected_edges"]
            print(f"[OK] Đã nạp xong {expected_nodes:,} nút và {expected_edges:,} cạnh.")

        print("\n=== [P2.4] CHẠY BỘ KIỂM CHỨNG CYPHER THỜI GIAN & NGOẠI LỆ ===")
        report = verify_temporal_graph(
            driver,
            database=settings.neo4j_database,
            expected_nodes=expected_nodes,
            expected_edges=expected_edges,
        )
        for name, detail in report["tests"].items():
            status = "PASS" if detail["passed"] else "FAIL"
            print(f"  [{status}] {name}")
        print("\nChi tiết báo cáo:")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["all_passed"] else 1
    finally:
        driver.close()


if __name__ == "__main__":
    raise SystemExit(main())
