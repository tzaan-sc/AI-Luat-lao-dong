"""CLI chạy đánh giá thống nhất (Phase 3–5).

Cách chạy:
    uv run python scripts/run_eval.py --system mock --split dev --no-mlflow
    uv run python scripts/run_eval.py --system M1_naive_rag --split dev
"""

from __future__ import annotations

import argparse
import json

from ct_legalrag.evaluation.eval_runner import mock_oracle_predict, run_evaluation


def main() -> int:
    parser = argparse.ArgumentParser(description="CT-LegalRAG Unified Evaluation Runner")
    parser.add_argument(
        "--system",
        required=True,
        choices=["mock", "M1_naive_rag", "M2_hybrid_rag", "M3_graph_rag", "M4_temporal_rag", "M5_ct_legalrag"],
    )
    parser.add_argument("--split", default="dev", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--no-mlflow", action="store_true")
    args = parser.parse_args()

    system_obj = None
    if args.system == "mock":
        predict_fn = lambda item: mock_oracle_predict(item, system_name="mock_oracle")  # noqa: E731
    elif args.system in {"M1_naive_rag", "M2_hybrid_rag", "M3_graph_rag", "M4_temporal_rag"}:
        from ct_legalrag.retrieval.baselines import BaselineRAGSystem

        system_obj = BaselineRAGSystem(args.system)
        predict_fn = system_obj.predict
    else:
        raise NotImplementedError(
            f"Hệ thống {args.system} sẽ được hoàn thiện ở Phase 4."
        )

    try:
        res = run_evaluation(
            system_name=args.system,
            predict_fn=predict_fn,
            split=args.split,
            limit=args.limit,
            log_mlflow=not args.no_mlflow,
        )
    finally:
        if system_obj is not None:
            system_obj.close()
    print(json.dumps(res["summary"]["overall"], ensure_ascii=False, indent=2))
    print(f"[OK] Đã lưu chi tiết -> {res['summary_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
