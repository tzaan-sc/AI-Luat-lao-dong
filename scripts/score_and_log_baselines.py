"""Chấm điểm 9 chỉ số, log toàn bộ M1–M4 (dev & test) lên MLflow và phân tích lỗi P3.7 trên dev.jsonl.

Cách chạy:
    uv run python scripts/score_and_log_baselines.py --preds-dir results/kaggle_baselines
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from ct_legalrag.evaluation.eval_runner import BENCH_DIR, load_jsonl, run_evaluation
from ct_legalrag.evaluation.schemas import PredictionRecord

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SYSTEMS = ["M1_naive_rag", "M2_hybrid_rag", "M3_graph_rag", "M4_temporal_rag"]


def score_split(preds_dir: Path, system_name: str, split: str, log_mlflow: bool = True) -> dict[str, Any]:
    raw_path = preds_dir / f"{system_name}_{split}_raw_preds.jsonl"
    if not raw_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dự đoán: {raw_path}")
    pred_map = {
        row["id"]: PredictionRecord(**row)
        for row in load_jsonl(raw_path)
    }

    def _lookup(item: dict[str, Any]) -> PredictionRecord:
        return pred_map[item["id"]]

    return run_evaluation(
        system_name=system_name,
        predict_fn=_lookup,
        split=split,
        log_mlflow=log_mlflow,
        extra_params={"execution_mode": "kaggle_gpu_vllm_batch"},
    )


def analyze_dev_errors(results_dir: Path) -> dict[str, Any]:
    """Phân tích lỗi sơ bộ (P3.7) CHỈ trên `dev.jsonl` (tuyệt đối không chạm `test.jsonl`)."""
    dev_items = {x["id"]: x for x in load_jsonl(BENCH_DIR / "dev.jsonl")}
    report: dict[str, Any] = {}

    for sys_name in SYSTEMS:
        pred_path = results_dir / f"{sys_name}_dev_predictions.jsonl"
        rows = load_jsonl(pred_path)
        err_counts: Counter[str] = Counter()
        examples: dict[str, list[dict[str, Any]]] = {
            "temporal_anachronism": [],
            "missed_condition": [],
            "missed_exception": [],
            "premature_verdict_underspecified": [],
            "hallucinated_citation": [],
        }

        for r in rows:
            it = dev_items[r["id"]]
            m = r["metrics"]
            if m["temporal_accuracy"] < 1.0:
                err_counts["temporal_anachronism"] += 1
                if len(examples["temporal_anachronism"]) < 3:
                    examples["temporal_anachronism"].append(
                        {"id": r["id"], "cat": it["category"], "date": it["event_date"], "cited": r["cited_unit_ids"][:4]}
                    )
            if m["condition_coverage"] is not None and m["condition_coverage"] < 1.0:
                err_counts["missed_condition"] += 1
                if len(examples["missed_condition"]) < 3:
                    examples["missed_condition"].append(
                        {"id": r["id"], "cat": it["category"], "cov": m["condition_coverage"], "verdict": f"{r['predicted_verdict']} vs {it['gold_verdict']}"}
                    )
            if m["exception_coverage"] is not None and m["exception_coverage"] < 1.0:
                err_counts["missed_exception"] += 1
                if len(examples["missed_exception"]) < 3:
                    examples["missed_exception"].append(
                        {"id": r["id"], "cat": it["category"], "cov": m["exception_coverage"], "verdict": f"{r['predicted_verdict']} vs {it['gold_verdict']}"}
                    )
            if it["is_underspecified"] and r["predicted_verdict"] != "CONDITIONAL_NEED_INFO":
                err_counts["premature_verdict_underspecified"] += 1
                if len(examples["premature_verdict_underspecified"]) < 3:
                    examples["premature_verdict_underspecified"].append(
                        {"id": r["id"], "pred": r["predicted_verdict"], "gold": it["gold_verdict"]}
                    )
            if m["hallucinated_citation_rate"] > 0.0:
                err_counts["hallucinated_citation"] += 1
                if len(examples["hallucinated_citation"]) < 3:
                    examples["hallucinated_citation"].append(
                        {"id": r["id"], "rate": m["hallucinated_citation_rate"], "cited": r["cited_unit_ids"][:4]}
                    )

        report[sys_name] = {
            "error_counts_out_of_50_dev": dict(err_counts),
            "sample_cases": examples,
        }
    return report


def write_markdown_report(
    summaries: dict[tuple[str, str], dict[str, Any]],
    dev_errors: dict[str, Any],
    out_path: Path,
) -> None:
    def _fmt(v: float) -> str:
        return f"{v * 100:.1f}%"

    lines = [
        "# BÁO CÁO KẾT QUẢ BASELINES M1–M4 & PHÂN TÍCH LỖI SƠ BỘ (PHASE 3 — GATE 3)",
        "",
        "> **LLM dùng chung:** `Qwen/Qwen3-4B` (`temperature=0.0`, `seed=42`, `enable_thinking=False`)  ",
        "> **Embedding / Reranker:** `BAAI/bge-m3` (3,976 units) + `BAAI/bge-reranker-v2-m3` (`top_n=8`)  ",
        "> **Theo dõi thực nghiệm:** Đã log đủ 8 runs (`M1–M4` × `dev`/`test`) trên MLflow (`http://localhost:5000`).  ",
        "> **Nguyên tắc chống rò rỉ:** Mục phân tích lỗi (Mục 3) **CHỈ** thực hiện trên `dev.jsonl` (50 câu); `test.jsonl` (150 câu) chỉ ghi nhận bảng điểm tổng hợp đóng băng.",
        "",
        "---",
        "",
        "## 1. Bảng kết quả tổng hợp 9 chỉ số trên `dev.jsonl` (50 câu)",
        "",
        "| Hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Halluc. Cit ↓ | Cond. Cov | Exc. Cov | Answer Acc | Faithful | Latency (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in SYSTEMS:
        o = summaries[(s, "dev")]["summary"]["overall"]
        lines.append(
            f"| **{s}** | {_fmt(o['recall@5'])} | {_fmt(o['recall@10'])} | {o['mrr']:.3f} | "
            f"{_fmt(o['temporal_accuracy'])} | {_fmt(o['citation_f1'])} | {_fmt(o['hallucinated_citation_rate'])} | "
            f"{_fmt(o['condition_coverage'])} | {_fmt(o['exception_coverage'])} | {_fmt(o['answer_accuracy'])} | "
            f"{_fmt(o['faithfulness'])} | {o['latency_sec']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 2. Bảng kết quả đối chứng đóng băng trên `test.jsonl` (150 câu)",
            "",
            "| Hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Halluc. Cit ↓ | Cond. Cov | Exc. Cov | Answer Acc | Faithful | Latency (s) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for s in SYSTEMS:
        o = summaries[(s, "test")]["summary"]["overall"]
        lines.append(
            f"| **{s}** | {_fmt(o['recall@5'])} | {_fmt(o['recall@10'])} | {o['mrr']:.3f} | "
            f"{_fmt(o['temporal_accuracy'])} | {_fmt(o['citation_f1'])} | {_fmt(o['hallucinated_citation_rate'])} | "
            f"{_fmt(o['condition_coverage'])} | {_fmt(o['exception_coverage'])} | {_fmt(o['answer_accuracy'])} | "
            f"{_fmt(o['faithfulness'])} | {o['latency_sec']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### Phân rã `Answer Accuracy` & `Temporal Accuracy` theo 6 nhóm câu hỏi trên `dev.jsonl`",
            "",
            "| Hệ thống | Q1_lookup | Q2_condition | Q3_exception | Q4_multihop | Q5_temporal (Ans / Temp) | Q6_compare (Ans / Temp) | Underspecified (5 câu) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for s in SYSTEMS:
        bc = summaries[(s, "dev")]["summary"]["by_category"]
        un = summaries[(s, "dev")]["summary"]["underspecified"]
        lines.append(
            f"| **{s}** | {_fmt(bc['Q1_lookup']['answer_accuracy'])} | "
            f"{_fmt(bc['Q2_condition']['answer_accuracy'])} | "
            f"{_fmt(bc['Q3_exception']['answer_accuracy'])} | "
            f"{_fmt(bc['Q4_multihop']['answer_accuracy'])} | "
            f"{_fmt(bc['Q5_temporal']['answer_accuracy'])} / {_fmt(bc['Q5_temporal']['temporal_accuracy'])} | "
            f"{_fmt(bc['Q6_compare']['answer_accuracy'])} / {_fmt(bc['Q6_compare']['temporal_accuracy'])} | "
            f"{_fmt(un['answer_accuracy'])} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Phân tích lỗi sơ bộ (P3.7 — CHỈ trên `dev.jsonl`, 50 câu)",
            "",
            "| Hệ thống | Lỗi sai hiệu lực thời gian | Bỏ sót điều kiện bắt buộc | Bỏ sót ngoại lệ ẩn | Đoán liều trên câu thiếu dữ kiện (/5) | Bịa/lệch trích dẫn |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for s in SYSTEMS:
        ec = dev_errors[s]["error_counts_out_of_50_dev"]
        lines.append(
            f"| **{s}** | {ec.get('temporal_anachronism', 0)} | "
            f"{ec.get('missed_condition', 0)} | {ec.get('missed_exception', 0)} | "
            f"{ec.get('premature_verdict_underspecified', 0)} / 5 | "
            f"{ec.get('hallucinated_citation', 0)} |"
        )

    lines.extend(
        [
            "",
            "### Nhận định làm động lực trực tiếp cho thiết kế **M5 CT-LegalRAG (Phase 4)**",
            "- Các con số lỗi trên `dev.jsonl` cho thấy khoảng trống thực chứng rõ rệt để Phase 4 giải quyết bằng **C1 (Graph-guided Condition Decomposition)**, **C2 (Hybrid Temporal Graph + Dual-Date Retrieval)** và **C3 (Condition & Exception Verification + Missing-Info Gate)**.",
            "",
        ]
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Score M1-M4 predictions, log MLflow, and generate P3.7 report")
    parser.add_argument("--preds-dir", type=Path, required=True)
    parser.add_argument("--no-mlflow", action="store_true")
    args = parser.parse_args()

    summaries: dict[tuple[str, str], dict[str, Any]] = {}
    for split in ("dev", "test"):
        for sys_name in SYSTEMS:
            res = score_split(args.preds_dir, sys_name, split, log_mlflow=not args.no_mlflow)
            summaries[(sys_name, split)] = res
            ov = res["summary"]["overall"]
            print(
                f"[OK] {sys_name:16s} ({split:4s}) | R@5={ov['recall@5']:.3f} | "
                f"Temp={ov['temporal_accuracy']:.3f} | Cond={ov['condition_coverage']:.3f} | "
                f"Exc={ov['exception_coverage']:.3f} | Ans={ov['answer_accuracy']:.3f} | "
                f"MLflow={res['mlflow_run_id']}"
            )

    dev_errors = analyze_dev_errors(PROJECT_ROOT / "results")
    report_path = PROJECT_ROOT / "docs" / "06_phase3_baseline_report.md"
    write_markdown_report(summaries, dev_errors, report_path)
    (PROJECT_ROOT / "results" / "dev_error_analysis_p3_7.json").write_text(
        json.dumps(dev_errors, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\n[OK] Đã xuất báo cáo Phase 3 & P3.7 -> {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
