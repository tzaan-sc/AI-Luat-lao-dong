"""Evaluation Runner thống nhất kèm MLflow Tracking cho M1–M5 (Phase 3 — P3.2)."""

from __future__ import annotations

import json
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ct_legalrag.config import Settings, get_settings
from ct_legalrag.evaluation.metrics import aggregate_metrics, evaluate_prediction
from ct_legalrag.evaluation.schemas import (
    ConditionAssessment,
    ExceptionAssessment,
    PredictionRecord,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
BENCH_DIR = PROJECT_ROOT / "data" / "benchmark"
RESULTS_DIR = PROJECT_ROOT / "results"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(ln)
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]


def get_git_commit() -> str:
    try:
        return (
            subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=PROJECT_ROOT)
            .decode()
            .strip()
        )
    except Exception:
        return "unknown"


def mock_oracle_predict(item: dict[str, Any], system_name: str = "mock_oracle") -> PredictionRecord:
    """Mock hệ thống giả lập hoàn hảo để kiểm thử end-to-end Evaluation Harness (P3.2)."""
    return PredictionRecord(
        id=item["id"],
        system_name=system_name,
        predicted_verdict=item["gold_verdict"],
        retrieved_unit_ids=list(item["gold_citations"]),
        cited_unit_ids=list(item["gold_citations"]),
        checked_conditions=[
            ConditionAssessment(
                condition_id=c["condition_id"],
                description=c["description"],
                status=c["expected_status"],
                citation=c.get("supporting_citation"),
            )
            for c in item.get("required_conditions", [])
        ],
        checked_exceptions=[
            ExceptionAssessment(
                exception_id=e["exception_id"],
                description=e["description"],
                status=e["expected_status"],
                citation=e.get("supporting_citation"),
            )
            for e in item.get("applicable_exceptions", [])
        ],
        answer_text=item["gold_answer_summary"],
        detected_event_date=item["event_date"],
        latency_sec=0.01,
        prompt_tokens=100,
        completion_tokens=50,
    )


def run_evaluation(
    *,
    system_name: str,
    predict_fn: Callable[[dict[str, Any]], PredictionRecord],
    split: str = "dev",
    limit: int | None = None,
    log_mlflow: bool = True,
    extra_params: dict[str, Any] | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Chạy đánh giá 1 hệ thống trên `dev.jsonl` hoặc `test.jsonl`, lưu JSONL & log MLflow."""
    cfg = settings or get_settings()
    bench_path = BENCH_DIR / f"{split}.jsonl"
    items = load_jsonl(bench_path)
    if limit is not None:
        items = items[:limit]

    unit_map = {u["unit_id"]: u for u in load_jsonl(UNITS_PATH)}

    predictions: list[PredictionRecord] = []
    per_item_scores: list[dict[str, Any]] = []

    for item in items:
        t0 = time.perf_counter()
        pred = predict_fn(item)
        if pred.latency_sec <= 0.0:
            pred.latency_sec = round(time.perf_counter() - t0, 4)
        predictions.append(pred)
        per_item_scores.append(evaluate_prediction(pred, item, unit_map))

    summary = aggregate_metrics(per_item_scores)

    # Lưu kết quả chi tiết vào `results/`
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    pred_out = RESULTS_DIR / f"{system_name}_{split}_predictions.jsonl"
    with pred_out.open("w", encoding="utf-8") as f:
        for pred, score in zip(predictions, per_item_scores, strict=True):
            row = pred.model_dump()
            row["metrics"] = score
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    summary_out = RESULTS_DIR / f"{system_name}_{split}_summary.json"
    summary_payload = {
        "system_name": system_name,
        "split": split,
        "git_commit": get_git_commit(),
        "params": extra_params or {},
        "summary": summary,
    }
    summary_out.write_text(
        json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Log lên MLflow (graceful nếu MLflow server chưa bật)
    mlflow_run_id = None
    if log_mlflow:
        try:
            import mlflow

            mlflow.set_tracking_uri(cfg.mlflow_tracking_uri)
            mlflow.set_experiment(cfg.mlflow_experiment_name)
            with mlflow.start_run(run_name=f"{system_name}_{split}") as run:
                mlflow_run_id = run.info.run_id
                mlflow.log_params(
                    {
                        "system_name": system_name,
                        "split": split,
                        "git_commit": get_git_commit(),
                        "llm_model": cfg.llm_model,
                        "embedding_model": cfg.embedding_model,
                        "reranker_model": cfg.reranker_model,
                        **(extra_params or {}),
                    }
                )
                for k, v in summary["overall"].items():
                    if isinstance(v, (int, float)):
                        mlflow.log_metric(k.replace("@", "_at_"), float(v))
                for cat, cat_m in summary["by_category"].items():
                    for k in ("recall@5", "temporal_accuracy", "condition_coverage", "exception_coverage", "answer_accuracy"):
                        mlflow.log_metric(f"{cat}_{k.replace('@', '_at_')}", float(cat_m[k]))
                mlflow.log_artifact(str(summary_out))
                mlflow.log_artifact(str(pred_out))
        except Exception as exc:
            print(f"[WARN] Không thể log MLflow ({cfg.mlflow_tracking_uri}): {exc}")

    return {
        "summary": summary,
        "predictions_path": str(pred_out),
        "summary_path": str(summary_out),
        "mlflow_run_id": mlflow_run_id,
    }
