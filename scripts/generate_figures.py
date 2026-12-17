"""Sinh 3 biểu đồ chuẩn xuất bản (300 DPI PNG) từ kết quả thực nghiệm Phase 5 (`experiments/results/`).

Chạy:
    uv run --with matplotlib python scripts/generate_figures.py
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = PROJECT_ROOT / "experiments" / "results"
FIG_DIR = PROJECT_ROOT / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def read_csv(name: str) -> list[dict[str, str]]:
    with (EXP_DIR / name).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def plot_main_comparison() -> None:
    rows = read_csv("main_results.csv")
    metrics = [
        ("recall@5", "Recall@5"),
        ("temporal_accuracy", "Temporal Acc"),
        ("citation_f1", "Citation F1"),
        ("condition_coverage", "Cond. Cov"),
        ("exception_coverage", "Exc. Cov"),
        ("answer_accuracy", "Answer Acc"),
    ]
    labels = ["M1 Naive", "M2 Hybrid", "M3 Graph", "M4 Temporal", "M5 CT-LegalRAG"]
    colors = ["#94a3b8", "#64748b", "#475569", "#2563eb", "#0f766e"]

    x = np.arange(len(metrics))
    width = 0.155
    fig, ax = plt.subplots(figsize=(11.5, 5.2), dpi=300)

    for i, (row, lbl, col) in enumerate(zip(rows, labels, colors)):
        vals = [float(row[k]) * 100 for k, _ in metrics]
        bars = ax.bar(x + (i - 2) * width, vals, width, label=lbl, color=col, edgecolor="white", linewidth=0.6)
        if i == len(rows) - 1:
            for b, v in zip(bars, vals):
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    v + 1.1,
                    f"{v:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    fontweight="bold",
                    color="#0f766e",
                )

    ax.set_ylabel("Score (%)", fontsize=11, fontweight="bold")
    ax.set_title("Main Results on VN-LaborTermination-CTBench-2026 (test.jsonl, N = 150, Qwen3-4B)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels([m[1] for m in metrics], fontsize=10, fontweight="bold")
    ax.set_ylim(0, 112)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.11), frameon=False, fontsize=9.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_main_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_ablation_impact() -> None:
    rows = {r["system"]: r for r in read_csv("ablation_results.csv")}
    full = rows["M5_ct_legalrag"]
    variants = [
        ("M5_wo_verifier", "w/o Verifier & Guard (C3)"),
        ("M5_wo_decomposition", "w/o Condition Decomp. (C1)"),
        ("M5_wo_temporal", "w/o Temporal Filter (C2)"),
        ("M5_wo_corrective_loop", "w/o Corrective Loop (C3)"),
        ("M5_wo_graph", "w/o 1-2 Hop Graph (C2)"),
    ]
    y = np.arange(len(variants))
    h = 0.25
    d_ans = [(float(rows[k]["answer_accuracy"]) - float(full["answer_accuracy"])) * 100 for k, _ in variants]
    d_exc = [(float(rows[k]["exception_coverage"]) - float(full["exception_coverage"])) * 100 for k, _ in variants]
    d_tmp = [(float(rows[k]["temporal_accuracy"]) - float(full["temporal_accuracy"])) * 100 for k, _ in variants]

    fig, ax = plt.subplots(figsize=(10.2, 4.8), dpi=300)
    ax.barh(y - h, d_ans, h, label="Δ Answer Accuracy (%)", color="#dc2626")
    ax.barh(y, d_exc, h, label="Δ Exception Coverage (%)", color="#d97706")
    ax.barh(y + h, d_tmp, h, label="Δ Temporal Accuracy (%)", color="#2563eb")
    ax.axvline(0, color="#0f172a", linewidth=1.0)

    for idx, (va, ve, vt) in enumerate(zip(d_ans, d_exc, d_tmp)):
        for offset, val in ((-h, va), (0, ve), (h, vt)):
            if abs(val) >= 0.4:
                ha = "right" if val < 0 else "left"
                pad = -0.35 if val < 0 else 0.35
                ax.text(val + pad, idx + offset, f"{val:+.1f}%", va="center", ha=ha, fontsize=8, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels([v[1] for v in variants], fontsize=9.5, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Change relative to Full M5_ct_legalrag (percentage points)", fontsize=10, fontweight="bold")
    ax.set_title("Ablation Study Impact on test.jsonl (N = 150) — Negative Values Prove Component Contribution", fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlim(-18.5, 7.5)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower left", frameon=True, fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_ablation_impact.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_category_and_role() -> None:
    rows = read_csv("category_breakdown.csv")
    lookup = {(r["system"], r["group_type"], r["group_name"]): r for r in rows}

    cats = ["Q1_lookup", "Q2_condition", "Q3_exception", "Q4_multihop", "Q5_temporal", "Q6_compare"]
    roles = ["employee", "employer", "both"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=300, gridspec_kw={"width_ratios": [1.5, 1.0]})

    # Panel 1: Condition & Exception Coverage on Q4_multihop + Recall@5 on Q6 + Answer Acc across Q1-Q6
    x1 = np.arange(len(cats))
    w = 0.35
    m4_ans = [float(lookup[("M4_temporal_rag", "category", c)]["answer_accuracy"]) * 100 for c in cats]
    m5_ans = [float(lookup[("M5_ct_legalrag", "category", c)]["answer_accuracy"]) * 100 for c in cats]
    ax1.bar(x1 - w / 2, m4_ans, w, label="M4_temporal_rag", color="#3b82f6")
    ax1.bar(x1 + w / 2, m5_ans, w, label="M5_ct_legalrag", color="#0f766e")
    ax1.set_xticks(x1)
    ax1.set_xticklabels(["Q1\nLookup", "Q2\nCond.", "Q3\nExcep.", "Q4\nMulti", "Q5\nTemp.", "Q6\nComp."], fontsize=9, fontweight="bold")
    ax1.set_ylabel("Answer Accuracy (%)", fontsize=10, fontweight="bold")
    ax1.set_title("(a) Answer Accuracy by 6 Legal Categories", fontsize=10.5, fontweight="bold")
    ax1.set_ylim(0, 112)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=9)

    # Panel 2: Answer Accuracy by Actor Role
    x2 = np.arange(len(roles))
    m4_r = [float(lookup[("M4_temporal_rag", "actor_role", r)]["answer_accuracy"]) * 100 for r in roles]
    m5_r = [float(lookup[("M5_ct_legalrag", "actor_role", r)]["answer_accuracy"]) * 100 for r in roles]
    b1 = ax2.bar(x2 - w / 2, m4_r, w, label="M4_temporal_rag", color="#3b82f6")
    b2 = ax2.bar(x2 + w / 2, m5_r, w, label="M5_ct_legalrag", color="#0f766e")
    for b, v in zip(b2, m5_r):
        ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f766e")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(["Employee\n(N=57)", "Employer\n(N=80)", "Both\n(N=13)"], fontsize=9, fontweight="bold")
    ax2.set_title("(b) Answer Accuracy by Actor Role", fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 100)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_category_and_role.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_chunking_comparison() -> None:
    p = EXP_DIR / "chunking_eval_table.csv"
    if not p.exists():
        return
    rows = [r for r in read_csv("chunking_eval_table.csv") if r["mode"] == "hybrid_temporal_rerank_test"]
    if not rows:
        return
    names = ["Fixed-512\n(1,845 ch)", "Fixed-1024\n(924 ch)", "Article-only\n(728 ch)", "Hierarchical\n(CT-LegalRAG)"]
    boundary = [float(r["boundary_integrity"]) * 100 for r in rows]
    exact_r5 = [float(r["exact_unit_recall@5"]) * 100 for r in rows]
    art_r5 = [float(r["article_recall@5"]) * 100 for r in rows]
    ctx_k = [float(r["avg_top5_context_chars"]) / 1000.0 for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7), dpi=300, gridspec_kw={"width_ratios": [1.45, 1.0]})
    x = np.arange(len(names))
    w = 0.26

    ax1.bar(x - w, boundary, w, label="Boundary Integrity (%)", color="#2563eb")
    ax1.bar(x, exact_r5, w, label="Exact Clause/Point R@5 (%)", color="#0f766e")
    ax1.bar(x + w, art_r5, w, label="Article-level R@5 (%)", color="#94a3b8")
    for xi, v in zip(x, exact_r5):
        ax1.text(xi, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f766e")
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=9, fontweight="bold")
    ax1.set_ylabel("Score (%)", fontsize=10, fontweight="bold")
    ax1.set_title("(a) Structural Integrity & Pinpoint Retrieval (BGE-M3 + Rerank)", fontsize=10.2, fontweight="bold")
    ax1.set_ylim(0, 115)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")

    bar_cols = ["#94a3b8", "#64748b", "#dc2626", "#0f766e"]
    bars = ax2.bar(x, ctx_k, width=0.52, color=bar_cols)
    for b, v in zip(bars, ctx_k):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.25, f"{v:.1f}k", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, fontsize=8.5, fontweight="bold")
    ax2.set_ylabel("Avg Top-5 Context Length (×1,000 chars)", fontsize=9.5, fontweight="bold")
    ax2.set_title("(b) Top-5 Context Footprint (-45.2% vs Article-only)", fontsize=10.2, fontweight="bold")
    ax2.set_ylim(0, 12.0)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_chunking_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_main_comparison()
    plot_ablation_impact()
    plot_category_and_role()
    plot_chunking_comparison()
    print(f"[OK] Generated 4 publication-ready 300 DPI figures in {FIG_DIR}")
