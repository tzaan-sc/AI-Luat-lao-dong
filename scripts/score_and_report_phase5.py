"""Chấm điểm toàn bộ Phase 5 (M5_ct_legalrag + 5 Ablations), log MLflow, Paired Bootstrap & xuất bảng báo cáo.

Cách chạy:
    uv run python scripts/score_and_report_phase5.py --preds-dir results/kaggle_phase5
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from ct_legalrag.evaluation.eval_runner import BENCH_DIR, load_jsonl, run_evaluation
from ct_legalrag.evaluation.schemas import ConditionAssessment, ExceptionAssessment, PredictionRecord
from ct_legalrag.evaluation.stats import extract_paired_metric_vectors, paired_bootstrap_test
from ct_legalrag.generation.answer_generator import render_deterministic_answer, sanitize_citations
from ct_legalrag.generation.llm_client import extract_json_object
from ct_legalrag.pipeline.ct_legalrag import build_ct_config
from ct_legalrag.reasoning.condition_extractor import (
    ConditionExtractor,
    DecompositionPlan,
    OntologyKnowledgeBase,
)
from ct_legalrag.reasoning.query_understanding import QueryUnderstandingModule
from ct_legalrag.reasoning.verifier import ConditionVerifier, enforce_answer_consistency
from ct_legalrag.retrieval.baselines import VALID_VERDICTS
from ct_legalrag.retrieval.ct_retriever import RetrievedEvidenceBundle

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_ROOT / "results"
EXP_RESULTS_DIR = PROJECT_ROOT / "experiments" / "results"

MAIN_SYSTEMS = [
    "M1_naive_rag",
    "M2_hybrid_rag",
    "M3_graph_rag",
    "M4_temporal_rag",
    "M5_ct_legalrag",
]

ABLATION_SYSTEMS = [
    "M5_ct_legalrag",
    "M5_wo_decomposition",
    "M5_wo_temporal",
    "M5_wo_graph",
    "M5_wo_verifier",
    "M5_wo_corrective_loop",
]

KEY_METRICS = [
    "recall@5",
    "recall@10",
    "mrr",
    "temporal_accuracy",
    "citation_f1",
    "hallucinated_citation_rate",
    "condition_coverage",
    "exception_coverage",
    "answer_accuracy",
    "faithfulness",
    "latency_sec",
]

STAT_METRICS = [
    "recall@5",
    "temporal_accuracy",
    "citation_f1",
    "condition_coverage",
    "exception_coverage",
    "answer_accuracy",
    "faithfulness",
]


def _recover_row_if_truncated(
    row: dict[str, Any],
    bench_item: dict[str, Any],
    system_name: str,
    *,
    kb: OntologyKnowledgeBase,
    qu: QueryUnderstandingModule,
    ext: ConditionExtractor,
    verifier: ConditionVerifier,
) -> dict[str, Any]:
    """Khôi phục công bằng các phản hồi JSON bị cắt cụt ở `max_tokens` (áp dụng đồng nhất cho M1–M5 & Ablations)."""
    raw_ans = str(row.get("answer_text") or "")
    stripped = raw_ans.lstrip()
    if not stripped.startswith("{"):
        return row

    parsed = extract_json_object(stripped)
    if not parsed:
        return row

    new_row = dict(row)
    ret_uids = list(row.get("retrieved_unit_ids") or [])
    raw_cited = [
        str(c).strip()
        for c in (parsed.get("cited_unit_ids") or [])
        if isinstance(c, str) and c.strip()
    ]

    if system_name.startswith("M5_") and system_name != "M5_wo_verifier":
        cfg = build_ct_config(system_name)
        an = qu.analyze(bench_item["query"])
        plan = (
            ext.decompose(bench_item["query"], an)
            if cfg.enable_condition_decomposition
            else DecompositionPlan(strategy="prompt_only", legal_events=an.legal_events)
        )
        bundle = RetrievedEvidenceBundle(
            passages=[{"unit_id": uid} for uid in ret_uids],
            dates_queried=[an.event_date] + ([an.comparison_date] if an.comparison_date else []),
        )
        allowed_dates = [an.event_date] + ([an.comparison_date] if an.comparison_date else [])
        matrix = verifier.parse_llm_matrix(parsed, an, plan, bundle)
        cited_ids = sanitize_citations(
            raw_cited,
            ret_uids,
            matrix,
            kb.unit_map,
            allowed_dates=allowed_dates,
            enable_temporal_filter=cfg.enable_temporal_filter,
            enable_postcheck=cfg.enable_citation_postcheck,
        )
        recovered_ans = str(parsed.get("answer_text") or "").strip()
        if recovered_ans:
            final_ans = enforce_answer_consistency(
                recovered_ans,
                consistent_verdict=matrix.consistent_verdict,
                preliminary_verdict=matrix.preliminary_verdict,
                missing_info_questions=matrix.missing_info_questions,
                cited_unit_ids=cited_ids,
            )
        else:
            final_ans = render_deterministic_answer(an, matrix, cited_ids)

        new_row["predicted_verdict"] = matrix.consistent_verdict
        new_row["cited_unit_ids"] = cited_ids
        new_row["checked_conditions"] = [
            {
                "condition_id": c.condition_id,
                "description": c.description,
                "status": c.status,
                "citation": c.citation,
            }
            for c in matrix.conditions
        ]
        new_row["checked_exceptions"] = [
            {
                "exception_id": e.exception_id,
                "description": e.description,
                "status": e.status,
                "citation": e.citation,
            }
            for e in matrix.exceptions
        ]
        new_row["answer_text"] = final_ans
        return new_row

    # Đối với M1–M4 và M5_wo_verifier: khôi phục đồng nhất các trường JSON bị cắt cụt
    verdict = parsed.get("predicted_verdict") or parsed.get("preliminary_verdict") or row.get("predicted_verdict")
    if verdict in VALID_VERDICTS:
        new_row["predicted_verdict"] = verdict
    if raw_cited:
        new_row["cited_unit_ids"] = raw_cited
    if parsed.get("checked_conditions"):
        new_row["checked_conditions"] = [
            {
                "condition_id": str(x.get("condition_id", "")),
                "description": str(x.get("description", "")),
                "status": x.get("status") if x.get("status") in {"SATISFIED", "VIOLATED", "MISSING_INFO", "NOT_APPLICABLE"} else "NOT_APPLICABLE",
                "citation": x.get("citation"),
            }
            for x in parsed["checked_conditions"]
            if isinstance(x, dict)
        ]
    if parsed.get("checked_exceptions"):
        new_row["checked_exceptions"] = [
            {
                "exception_id": str(x.get("exception_id", "")),
                "description": str(x.get("description", "")),
                "status": x.get("status") if x.get("status") in {"TRIGGERED_VIOLATED", "TRIGGERED_WAIVED", "MISSING_INFO", "NOT_APPLICABLE"} else "NOT_APPLICABLE",
                "citation": x.get("citation"),
            }
            for x in parsed["checked_exceptions"]
            if isinstance(x, dict)
        ]
    if parsed.get("answer_text"):
        new_row["answer_text"] = str(parsed["answer_text"])
    return new_row


def score_raw_file(
    preds_dir: Path,
    system_name: str,
    split: str,
    log_mlflow: bool,
    *,
    kb: OntologyKnowledgeBase,
    qu: QueryUnderstandingModule,
    ext: ConditionExtractor,
    verifier: ConditionVerifier,
) -> dict[str, Any]:
    raw_path = preds_dir / f"{system_name}_{split}_raw_preds.jsonl"
    if not raw_path.exists():
        raise FileNotFoundError(f"Thiếu file dự đoán: {raw_path}")
    bench_map = {x["id"]: x for x in load_jsonl(BENCH_DIR / f"{split}.jsonl")}
    recovered_cnt = 0
    pred_map: dict[str, PredictionRecord] = {}
    for row in load_jsonl(raw_path):
        was_clipped = str(row.get("answer_text") or "").lstrip().startswith("{")
        fixed = _recover_row_if_truncated(
            row, bench_map[row["id"]], system_name, kb=kb, qu=qu, ext=ext, verifier=verifier
        )
        if was_clipped and fixed is not row:
            recovered_cnt += 1
        pred_map[fixed["id"]] = PredictionRecord(**fixed)

    return run_evaluation(
        system_name=system_name,
        predict_fn=lambda it: pred_map[it["id"]],
        split=split,
        log_mlflow=log_mlflow,
        extra_params={
            "execution_mode": "kaggle_dual_t4_vllm_phase5",
            "truncated_json_recovered": recovered_cnt,
        },
    )


def load_summary(system_name: str, split: str) -> dict[str, Any]:
    p = RESULTS_DIR / f"{system_name}_{split}_summary.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    return raw.get("summary", raw)


def write_csv_table(systems: list[str], split: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["system"] + KEY_METRICS)
        for s in systems:
            ov = load_summary(s, split)["overall"]
            writer.writerow([s] + [round(float(ov.get(m, 0.0)), 4) for m in KEY_METRICS])


def write_category_breakdown_csv(out_path: Path) -> None:
    test_items = {x["id"]: x for x in load_jsonl(BENCH_DIR / "test.jsonl")}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "system",
                "group_type",
                "group_name",
                "count",
                "recall@5",
                "temporal_accuracy",
                "condition_coverage",
                "exception_coverage",
                "answer_accuracy",
            ]
        )
        for s in MAIN_SYSTEMS:
            summary = load_summary(s, "test")
            for cat, vals in summary["by_category"].items():
                writer.writerow(
                    [
                        s,
                        "category",
                        cat,
                        vals["num_samples"],
                        vals["recall@5"],
                        vals["temporal_accuracy"],
                        vals["condition_coverage"],
                        vals["exception_coverage"],
                        vals["answer_accuracy"],
                    ]
                )
            un = summary["underspecified"]
            writer.writerow(
                [
                    s,
                    "subset",
                    "underspecified",
                    un["num_samples"],
                    un["recall@5"],
                    un["temporal_accuracy"],
                    un["condition_coverage"],
                    un["exception_coverage"],
                    un["answer_accuracy"],
                ]
            )
            # Breakdown theo actor_role (employee | employer | both)
            rows = load_jsonl(RESULTS_DIR / f"{s}_test_predictions.jsonl")
            for role in ("employee", "employer", "both"):
                sub = [r for r in rows if test_items[r["id"]]["actor_role"] == role]
                if not sub:
                    continue
                def _m(k: str) -> float:
                    vals = [r["metrics"][k] for r in sub if r["metrics"].get(k) is not None]
                    return round(sum(vals) / len(vals), 4) if vals else 0.0

                writer.writerow(
                    [
                        s,
                        "actor_role",
                        role,
                        len(sub),
                        _m("recall@5"),
                        _m("temporal_accuracy"),
                        _m("condition_coverage"),
                        _m("exception_coverage"),
                        _m("answer_accuracy"),
                    ]
                )


def run_all_statistical_tests() -> dict[str, Any]:
    m5_preds = load_jsonl(RESULTS_DIR / "M5_ct_legalrag_test_predictions.jsonl")
    comparisons: dict[str, Any] = {}
    targets = [s for s in (MAIN_SYSTEMS + ABLATION_SYSTEMS) if s != "M5_ct_legalrag"]
    for other in dict.fromkeys(targets):
        other_preds = load_jsonl(RESULTS_DIR / f"{other}_test_predictions.jsonl")
        comparisons[f"M5_vs_{other}"] = {}
        for metric in STAT_METRICS:
            va, vb = extract_paired_metric_vectors(m5_preds, other_preds, metric)
            comparisons[f"M5_vs_{other}"][metric] = paired_bootstrap_test(
                va, vb, n_resamples=10_000, seed=42
            )
    return comparisons


def export_blinded_human_eval_sheet(out_path: Path) -> None:
    """Xuất 30 câu phân tầng (5 câu/nhóm) ẩn danh mô hình (System A vs System B) cho P5.5."""
    test_items = load_jsonl(BENCH_DIR / "test.jsonl")
    m4_map = {r["id"]: r for r in load_jsonl(RESULTS_DIR / "M4_temporal_rag_test_predictions.jsonl")}
    m5_map = {r["id"]: r for r in load_jsonl(RESULTS_DIR / "M5_ct_legalrag_test_predictions.jsonl")}

    rng = random.Random(42)
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for it in test_items:
        by_cat.setdefault(it["category"], []).append(it)

    sampled: list[dict[str, Any]] = []
    for cat in sorted(by_cat):
        pool = list(by_cat[cat])
        rng.shuffle(pool)
        sampled.extend(pool[:5])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "sample_no",
                "id",
                "category",
                "event_date",
                "query",
                "gold_verdict",
                "blind_order",
                "system_A_verdict",
                "system_A_answer",
                "system_B_verdict",
                "system_B_answer",
                "A_legal_correctness_1_5",
                "A_condition_completeness_1_5",
                "A_clarity_1_5",
                "B_legal_correctness_1_5",
                "B_condition_completeness_1_5",
                "B_clarity_1_5",
                "preferred_A_or_B_or_Tie",
            ]
        )
        for idx, it in enumerate(sampled, start=1):
            flip = rng.random() < 0.5
            r4, r5 = m4_map[it["id"]], m5_map[it["id"]]
            sys_a, sys_b = (r5, r4) if not flip else (r4, r5)
            order_tag = "A=M5|B=M4" if not flip else "A=M4|B=M5"
            writer.writerow(
                [
                    idx,
                    it["id"],
                    it["category"],
                    it["event_date"],
                    it["query"],
                    it["gold_verdict"],
                    order_tag,
                    sys_a["predicted_verdict"],
                    sys_a["answer_text"][:1500],
                    sys_b["predicted_verdict"],
                    sys_b["answer_text"][:1500],
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                ]
            )


def write_phase5_markdown_report(stats: dict[str, Any], out_path: Path) -> None:
    def _p(v: float) -> str:
        return f"{v * 100:.1f}%"

    def _sig_mark(comp_key: str, metric: str) -> str:
        s = stats.get(comp_key, {}).get(metric, {}).get("significance", "")
        return f" <sup>{s}</sup>" if s and s != "ns" else ""

    lines = [
        "# BÁO CÁO THỰC NGHIỆM TOÀN DIỆN, ABLATION STUDY & KIỂM ĐỊNH THỐNG KÊ (PHASE 5 — GATE 5)",
        "",
        "> **Tập kiểm thử chính thức:** `data/benchmark/test.jsonl` (150 câu đóng băng, phân tầng 6 nhóm, 13 câu thiếu dữ kiện).  ",
        "> **Tính công bằng:** Cả 5 hệ thống (`M1–M5`) và 5 biến thể Ablation dùng chung `Qwen/Qwen3-4B` (`temp=0.0, seed=42`), `BAAI/bge-m3`, `BAAI/bge-reranker-v2-m3`, corpus 3,976 đơn vị.  ",
        "> **Kiểm định thống kê:** Paired Bootstrap Resampling (`n = 10,000`, `seed = 42`, hai phía): `* p < 0.05`, `** p < 0.01`, `*** p < 0.001` (so với `M4_temporal_rag`).",
        "",
        "---",
        "",
        "## 1. Bảng kết quả chính — Main Table (`M1 → M5` trên `test.jsonl`, N = 150)",
        "",
        "| Hệ thống | Recall@5 | Recall@10 | MRR | Temporal Acc | Citation F1 | Halluc. Cit ↓ | Cond. Cov | Exc. Cov | Answer Acc | Faithful | Latency (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in MAIN_SYSTEMS:
        o = load_summary(s, "test")["overall"]
        is_m5 = s == "M5_ct_legalrag"
        b = "**" if is_m5 else ""
        lines.append(
            f"| {b}{s}{b} | {b}{_p(o['recall@5'])}{_sig_mark('M5_vs_M4_temporal_rag', 'recall@5') if is_m5 else ''}{b} | "
            f"{b}{_p(o['recall@10'])}{b} | {b}{o['mrr']:.3f}{b} | "
            f"{b}{_p(o['temporal_accuracy'])}{_sig_mark('M5_vs_M4_temporal_rag', 'temporal_accuracy') if is_m5 else ''}{b} | "
            f"{b}{_p(o['citation_f1'])}{_sig_mark('M5_vs_M4_temporal_rag', 'citation_f1') if is_m5 else ''}{b} | "
            f"{b}{_p(o['hallucinated_citation_rate'])}{b} | "
            f"{b}{_p(o['condition_coverage'])}{_sig_mark('M5_vs_M4_temporal_rag', 'condition_coverage') if is_m5 else ''}{b} | "
            f"{b}{_p(o['exception_coverage'])}{_sig_mark('M5_vs_M4_temporal_rag', 'exception_coverage') if is_m5 else ''}{b} | "
            f"{b}{_p(o['answer_accuracy'])}{_sig_mark('M5_vs_M4_temporal_rag', 'answer_accuracy') if is_m5 else ''}{b} | "
            f"{b}{_p(o['faithfulness'])}{_sig_mark('M5_vs_M4_temporal_rag', 'faithfulness') if is_m5 else ''}{b} | "
            f"{o['latency_sec']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 2. Bảng Ablation Study — Phân rã đóng góp từng thành phần (`test.jsonl`, N = 150)",
            "",
            "| Biến thể hệ thống | Recall@5 | Temporal Acc | Citation F1 | Cond. Cov | Exc. Cov | Answer Acc | Δ Answer Acc vs Full |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    m5_ans = load_summary("M5_ct_legalrag", "test")["overall"]["answer_accuracy"]
    for s in ABLATION_SYSTEMS:
        o = load_summary(s, "test")["overall"]
        delta = (o["answer_accuracy"] - m5_ans) * 100
        d_str = "—" if s == "M5_ct_legalrag" else f"{delta:+.1f}%"
        lines.append(
            f"| **{s}** | {_p(o['recall@5'])} | {_p(o['temporal_accuracy'])} | {_p(o['citation_f1'])} | "
            f"{_p(o['condition_coverage'])} | {_p(o['exception_coverage'])} | **{_p(o['answer_accuracy'])}** | {d_str} |"
        )

    lines.extend(
        [
            "",
            "## 3. Phân tích `Answer Accuracy` theo 6 nhóm câu hỏi & Underspecified (`test.jsonl`)",
            "",
            "| Hệ thống | Q1_lookup | Q2_condition | Q3_exception | Q4_multihop | Q5_temporal | Q6_compare | Underspecified (13 câu) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for s in MAIN_SYSTEMS:
        sm = load_summary(s, "test")
        bc = sm["by_category"]
        un = sm["underspecified"]
        lines.append(
            f"| **{s}** | {_p(bc['Q1_lookup']['answer_accuracy'])} | {_p(bc['Q2_condition']['answer_accuracy'])} | "
            f"{_p(bc['Q3_exception']['answer_accuracy'])} | {_p(bc['Q4_multihop']['answer_accuracy'])} | "
            f"{_p(bc['Q5_temporal']['answer_accuracy'])} | {_p(bc['Q6_compare']['answer_accuracy'])} | "
            f"**{_p(un['answer_accuracy'])}** |"
        )

    lines.extend(
        [
            "",
            "## 4. Tóm tắt Kiểm định Thống kê Paired Bootstrap (`M5_ct_legalrag` vs `M4_temporal_rag`, `n=10,000`)",
            "",
            "| Chỉ số | M5 Full | M4 Baseline | Hiệu số (Δ) | 95% CI | p-value | Ý nghĩa |",
            "|---|---:|---:|---:|---|---:|:---:|",
        ]
    )
    comp = stats["M5_vs_M4_temporal_rag"]
    for m in STAT_METRICS:
        st = comp[m]
        lines.append(
            f"| `{m}` | {_p(st['mean_a'])} | {_p(st['mean_b'])} | **{st['delta']*100:+.2f}%** | "
            f"[{st['ci95_low']*100:+.2f}%, {st['ci95_high']*100:+.2f}%] | {st['p_value']:.5f} | `{st['significance']}` |"
        )

    lines.extend(
        [
            "",
            "## 5. So sánh tiến bộ trên `dev.jsonl` (`M4` vs `M5_ct_legalrag`)",
            "",
        ]
    )
    m4_dev = load_summary("M4_temporal_rag", "dev")["overall"]
    m5_dev = load_summary("M5_ct_legalrag", "dev")["overall"]
    lines.extend(
        [
            "| Hệ thống (`dev`, N=50) | Recall@5 | Temporal Acc | Citation F1 | Cond. Cov | Exc. Cov | Answer Acc | Faithful |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
            f"| M4_temporal_rag | {_p(m4_dev['recall@5'])} | {_p(m4_dev['temporal_accuracy'])} | {_p(m4_dev['citation_f1'])} | {_p(m4_dev['condition_coverage'])} | {_p(m4_dev['exception_coverage'])} | {_p(m4_dev['answer_accuracy'])} | {_p(m4_dev['faithfulness'])} |",
            f"| **M5_ct_legalrag** | **{_p(m5_dev['recall@5'])}** | **{_p(m5_dev['temporal_accuracy'])}** | **{_p(m5_dev['citation_f1'])}** | **{_p(m5_dev['condition_coverage'])}** | **{_p(m5_dev['exception_coverage'])}** | **{_p(m5_dev['answer_accuracy'])}** | **{_p(m5_dev['faithfulness'])}** |",
            "",
        ]
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Score Phase 5 M5 + Ablations, log MLflow, run Bootstrap & export report")
    parser.add_argument("--preds-dir", type=Path, required=True)
    parser.add_argument("--baselines-dir", type=Path, default=None, help="Tùy chọn: chấm lại đồng nhất M1–M4 cùng bộ khôi phục JSON")
    parser.add_argument("--no-mlflow", action="store_true")
    args = parser.parse_args()

    kb = OntologyKnowledgeBase()
    qu = QueryUnderstandingModule(llm_client=None, use_llm=False)
    ext = ConditionExtractor(ontology_kb=kb, strategy="graph_guided")
    verifier = ConditionVerifier(llm_client=None)

    # 0. Nếu truyền --baselines-dir, chấm lại công bằng M1–M4 với cùng trình khôi phục JSON bị cắt cụt
    if args.baselines_dir is not None and args.baselines_dir.exists():
        for split in ("dev", "test"):
            for sys_name in ("M1_naive_rag", "M2_hybrid_rag", "M3_graph_rag", "M4_temporal_rag"):
                res = score_raw_file(
                    args.baselines_dir, sys_name, split, log_mlflow=not args.no_mlflow,
                    kb=kb, qu=qu, ext=ext, verifier=verifier,
                )
                ov = res["summary"]["overall"]
                print(
                    f"[OK] {sys_name:22s} ({split:4s}) | R@5={ov['recall@5']:.3f} | "
                    f"Temp={ov['temporal_accuracy']:.3f} | Cond={ov['condition_coverage']:.3f} | "
                    f"Exc={ov['exception_coverage']:.3f} | Ans={ov['answer_accuracy']:.3f} | "
                    f"Faith={ov['faithfulness']:.3f}"
                )

    # 1. Score M5 dev + test and all 5 Ablations on test
    targets = [("M5_ct_legalrag", "dev"), ("M5_ct_legalrag", "test")] + [
        (sys_name, "test") for sys_name in ABLATION_SYSTEMS if sys_name != "M5_ct_legalrag"
    ]
    for sys_name, split in targets:
        res = score_raw_file(
            args.preds_dir, sys_name, split, log_mlflow=not args.no_mlflow,
            kb=kb, qu=qu, ext=ext, verifier=verifier,
        )
        ov = res["summary"]["overall"]
        print(
            f"[OK] {sys_name:22s} ({split:4s}) | R@5={ov['recall@5']:.3f} | "
            f"Temp={ov['temporal_accuracy']:.3f} | Cond={ov['condition_coverage']:.3f} | "
            f"Exc={ov['exception_coverage']:.3f} | Ans={ov['answer_accuracy']:.3f} | "
            f"Faith={ov['faithfulness']:.3f}"
        )

    # 2. Export CSV tables, statistical tests, blinded human eval sheet, and Phase 5 report
    EXP_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    write_csv_table(MAIN_SYSTEMS, "test", EXP_RESULTS_DIR / "main_results.csv")
    write_csv_table(ABLATION_SYSTEMS, "test", EXP_RESULTS_DIR / "ablation_results.csv")
    write_category_breakdown_csv(EXP_RESULTS_DIR / "category_breakdown.csv")

    stats = run_all_statistical_tests()
    (EXP_RESULTS_DIR / "statistical_significance.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    export_blinded_human_eval_sheet(EXP_RESULTS_DIR / "human_eval_sample_30.csv")

    report_path = PROJECT_ROOT / "docs" / "08_phase5_experiments_and_ablation.md"
    write_phase5_markdown_report(stats, report_path)
    print(f"\n[OK] Đã xuất toàn bộ bảng CSV, Paired Bootstrap & báo cáo Phase 5 -> {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
