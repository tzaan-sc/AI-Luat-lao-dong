"""P10.1 — Tổng hợp & Tính toán Thống kê Đánh giá Con người Mù (Blinded Human Evaluation).

Chức năng:
  1. Chuẩn bị 2 phiếu chấm mù (`--prepare-raters`) bỏ cột `blind_order` để 2 người chấm độc lập
     (sinh viên/cử nhân Luật, HR pháp chế) điền điểm mà không biết câu nào là M4 hay M5.
  2. Giải mã cột `blind_order`, tính điểm trung bình 3 tiêu chí (1–5) cho `M4_temporal_rag`
     vs `M5_ct_legalrag` và tỷ lệ thắng/hòa/thua (`Win / Tie / Loss`).
  3. Tính **Cohen's Kappa** giữa 2 người chấm trên biến `preferred_A_or_B_or_Tie` và điểm rời rạc.
  4. Tính hệ số tương quan **Spearman ρ** & **Pearson r** giữa điểm `Condition Completeness`
     của chuyên gia với chỉ số tự động `condition_coverage` / `answer_accuracy` của CT-LegalRAG.
  5. Xuất báo cáo Markdown (`experiments/results/human_eval_summary.md`); nếu phiếu chấm chưa
     được điền điểm, báo cáo trung thực trạng thái chờ chấm (tuyệt đối không tự bịa số).

Cách chạy:
    uv run python scripts/compute_human_eval.py --prepare-raters
    uv run python scripts/compute_human_eval.py --rater1 experiments/results/human_eval_sample_30.csv
    uv run python scripts/compute_human_eval.py --rater1 r1.csv --rater2 r2.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXP_DIR = PROJECT_ROOT / "experiments" / "results"
DEFAULT_SAMPLE_CSV = EXP_DIR / "human_eval_sample_30.csv"
DEFAULT_SUMMARY_MD = EXP_DIR / "human_eval_summary.md"
DEFAULT_M5_PREDS = PROJECT_ROOT / "results" / "kaggle_phase5" / "M5_ct_legalrag_test_predictions.jsonl"

SCORE_COLS = (
    "A_legal_correctness_1_5",
    "A_condition_completeness_1_5",
    "A_clarity_1_5",
    "B_legal_correctness_1_5",
    "B_condition_completeness_1_5",
    "B_clarity_1_5",
)


def _rank_with_ties(values: list[float]) -> np.ndarray:
    """Xếp hạng trung bình khi có giá trị bằng nhau để tính Spearman rho chuẩn."""
    arr = np.asarray(values, dtype=np.float64)
    n = len(arr)
    order = np.argsort(arr, kind="mergesort")
    ranks = np.empty(n, dtype=np.float64)
    i = 0
    while i < n:
        j = i
        val = arr[order[i]]
        while j + 1 < n and arr[order[j + 1]] == val:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        i = j + 1
    return ranks


def compute_pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(x) != len(y):
        return None
    xa = np.asarray(x, dtype=np.float64)
    ya = np.asarray(y, dtype=np.float64)
    xd = xa - xa.mean()
    yd = ya - ya.mean()
    denom = float(math.sqrt(float((xd * xd).sum()) * float((yd * yd).sum())))
    if denom <= 1e-12:
        return None
    return float((xd * yd).sum() / denom)


def compute_spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(x) != len(y):
        return None
    rx = _rank_with_ties(x)
    ry = _rank_with_ties(y)
    return compute_pearson(rx.tolist(), ry.tolist())


def compute_cohens_kappa(labels_1: list[str], labels_2: list[str]) -> dict[str, float | int | None]:
    """Tính hệ số đồng thuận Cohen's Kappa và tỷ lệ trùng khớp trực tiếp."""
    pairs = [
        (a.strip(), b.strip())
        for a, b in zip(labels_1, labels_2, strict=False)
        if a and b and a.strip() and b.strip()
    ]
    n = len(pairs)
    if n == 0:
        return {"n": 0, "agreement": None, "kappa": None}

    po = sum(1 for a, b in pairs if a == b) / n
    cats = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    pe = sum(
        (sum(1 for a, _ in pairs if a == c) / n) * (sum(1 for _, b in pairs if b == c) / n)
        for c in cats
    )
    if abs(1.0 - pe) <= 1e-12:
        kappa = 1.0 if po >= 1.0 - 1e-12 else 0.0
    else:
        kappa = (po - pe) / (1.0 - pe)
    return {"n": n, "agreement": round(po, 4), "kappa": round(kappa, 4)}


def _parse_score(val: Any) -> float | None:
    s = str(val or "").strip()
    if not s:
        return None
    try:
        num = float(s)
    except ValueError:
        return None
    return num if 1.0 <= num <= 5.0 else None


def _decode_blind_row(row: dict[str, str]) -> tuple[str, str]:
    """Trả về `(system_A_name, system_B_name)` từ cột `blind_order`."""
    order = (row.get("blind_order") or "A=M4|B=M5").strip()
    if "A=M5" in order:
        return "M5", "M4"
    return "M4", "M5"


def prepare_blind_rater_sheets(source_csv: Path, out_dir: Path) -> tuple[Path, Path]:
    """Xuất 2 phiếu chấm ẩn cột `blind_order` dành cho Rater 1 & Rater 2."""
    with source_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        cols = [c for c in (reader.fieldnames or []) if c != "blind_order"]

    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for idx in (1, 2):
        p = out_dir / f"human_eval_rater_{idx}_blind.csv"
        with p.open("w", encoding="utf-8-sig", newline="") as wf:
            writer = csv.DictWriter(wf, fieldnames=cols)
            writer.writeheader()
            for r in rows:
                writer.writerow({c: r.get(c, "") for c in cols})
        paths.append(p)
    return paths[0], paths[1]


def evaluate_human_sheets(
    rater1_rows: list[dict[str, str]],
    rater2_rows: list[dict[str, str]] | None = None,
    *,
    sample_rows: list[dict[str, str]] | None = None,
    m5_preds_path: Path = DEFAULT_M5_PREDS,
) -> dict[str, Any]:
    """Tổng hợp điểm A/B đã giải mù, Cohen's Kappa và Spearman với chỉ số tự động."""
    blind_map: dict[str, dict[str, str]] = {}
    for r in sample_rows or rater1_rows:
        if r.get("id"):
            blind_map[r["id"]] = r

    auto_scores: dict[str, dict[str, float]] = {}
    if m5_preds_path.exists():
        for ln in m5_preds_path.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            item = json.loads(ln)
            m = item.get("metrics") or {}
            auto_scores[item["id"]] = {
                "condition_coverage": float(m.get("condition_coverage", 0.0)),
                "answer_accuracy": float(m.get("answer_accuracy", 0.0)),
            }

    sys_scores: dict[str, dict[str, list[float]]] = {
        "M4": {"legal": [], "condition": [], "clarity": []},
        "M5": {"legal": [], "condition": [], "clarity": []},
    }
    pref_counts = {"M5": 0, "M4": 0, "Tie": 0}
    human_m5_cond_by_id: dict[str, list[float]] = {}
    r1_prefs_by_id: dict[str, str] = {}

    def _consume(rows: list[dict[str, str]], collect_r1: bool = False) -> int:
        scored = 0
        for row in rows:
            qid = (row.get("id") or "").strip()
            ref = blind_map.get(qid, row)
            sys_a, sys_b = _decode_blind_row(ref)

            a_leg = _parse_score(row.get("A_legal_correctness_1_5"))
            a_cnd = _parse_score(row.get("A_condition_completeness_1_5"))
            a_clr = _parse_score(row.get("A_clarity_1_5"))
            b_leg = _parse_score(row.get("B_legal_correctness_1_5"))
            b_cnd = _parse_score(row.get("B_condition_completeness_1_5"))
            b_clr = _parse_score(row.get("B_clarity_1_5"))
            pref_raw = (row.get("preferred_A_or_B_or_Tie") or "").strip()

            if any(v is not None for v in (a_leg, a_cnd, a_clr, b_leg, b_cnd, b_clr)) or pref_raw:
                scored += 1

            for sys_name, leg, cnd, clr in ((sys_a, a_leg, a_cnd, a_clr), (sys_b, b_leg, b_cnd, b_clr)):
                if leg is not None:
                    sys_scores[sys_name]["legal"].append(leg)
                if cnd is not None:
                    sys_scores[sys_name]["condition"].append(cnd)
                    if sys_name == "M5" and qid:
                        human_m5_cond_by_id.setdefault(qid, []).append(cnd)
                if clr is not None:
                    sys_scores[sys_name]["clarity"].append(clr)

            pref_norm = pref_raw.upper()
            mapped_pref = ""
            if pref_norm == "A":
                mapped_pref = sys_a
                pref_counts[sys_a] += 1
            elif pref_norm == "B":
                mapped_pref = sys_b
                pref_counts[sys_b] += 1
            elif pref_norm == "TIE":
                mapped_pref = "Tie"
                pref_counts["Tie"] += 1

            if collect_r1 and qid and mapped_pref:
                r1_prefs_by_id[qid] = mapped_pref
        return scored

    r1_scored = _consume(rater1_rows, collect_r1=True)
    r2_scored = 0
    kappa_pref: dict[str, Any] = {"n": 0, "agreement": None, "kappa": None}
    if rater2_rows is not None:
        r2_scored = _consume(rater2_rows, collect_r1=False)
        r1_vec: list[str] = []
        r2_vec: list[str] = []
        for row in rater2_rows:
            qid = (row.get("id") or "").strip()
            ref = blind_map.get(qid, row)
            sys_a, sys_b = _decode_blind_row(ref)
            pr = (row.get("preferred_A_or_B_or_Tie") or "").strip().upper()
            mp = sys_a if pr == "A" else (sys_b if pr == "B" else ("Tie" if pr == "TIE" else ""))
            if qid in r1_prefs_by_id and mp:
                r1_vec.append(r1_prefs_by_id[qid])
                r2_vec.append(mp)
        kappa_pref = compute_cohens_kappa(r1_vec, r2_vec)

    # Tương quan Spearman giữa Human Condition Completeness (M5) và chỉ số tự động
    h_vals: list[float] = []
    auto_cond_vals: list[float] = []
    auto_acc_vals: list[float] = []
    for qid, scores in sorted(human_m5_cond_by_id.items()):
        if qid in auto_scores and scores:
            h_vals.append(float(sum(scores) / len(scores)))
            auto_cond_vals.append(auto_scores[qid]["condition_coverage"])
            auto_acc_vals.append(auto_scores[qid]["answer_accuracy"])

    def _mean_or_none(vals: list[float]) -> float | None:
        return round(float(sum(vals) / len(vals)), 3) if vals else None

    return {
        "total_items": len(blind_map) or len(rater1_rows),
        "rater1_scored": r1_scored,
        "rater2_scored": r2_scored,
        "m4_means": {k: _mean_or_none(v) for k, v in sys_scores["M4"].items()},
        "m5_means": {k: _mean_or_none(v) for k, v in sys_scores["M5"].items()},
        "preference_counts": pref_counts,
        "inter_rater_kappa": kappa_pref,
        "spearman_condition_coverage": compute_spearman(h_vals, auto_cond_vals),
        "spearman_answer_accuracy": compute_spearman(h_vals, auto_acc_vals),
        "pearson_condition_coverage": compute_pearson(h_vals, auto_cond_vals),
        "correlation_n": len(h_vals),
    }


def render_human_eval_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# Kết quả Đánh giá Con người Mù (P5.4 / P10.1 — Blinded Human Evaluation)",
        "",
        f"- **Tổng số ca lấy mẫu phân tầng (`seed=42`):** `{summary['total_items']}` ca (`M4_temporal_rag` vs `M5_ct_legalrag` ẩn danh A/B).",
        f"- **Số ca đã chấm:** Người chấm 1 = `{summary['rater1_scored']}/{summary['total_items']}` • Người chấm 2 = `{summary['rater2_scored']}/{summary['total_items']}`.",
        "",
    ]

    if summary["rater1_scored"] == 0:
        lines.extend(
            [
                "> **Trạng thái hiện tại:** Phiếu chấm `experiments/results/human_eval_sample_30.csv` (và 2 bản phiếu mù tách riêng `human_eval_rater_1_blind.csv`, `human_eval_rater_2_blind.csv`) đã sẵn sàng nhưng **chưa có chữ ký/điểm chấm thực tế từ người chấm độc lập**.",
                ">",
                "> Sau khi 2 người chấm điền cột `A_*/B_*` và `preferred_A_or_B_or_Tie`, chạy lệnh sau để cập nhật tức thì Cohen's Kappa và Spearman ρ:",
                "> ```powershell",
                "> uv run python scripts/compute_human_eval.py --rater1 experiments/results/human_eval_rater_1_blind.csv --rater2 experiments/results/human_eval_rater_2_blind.csv",
                "> ```",
                "",
            ]
        )
        return "\n".join(lines)

    def _f(v: float | None) -> str:
        return f"{v:.3f}" if v is not None else "N/A"

    m4 = summary["m4_means"]
    m5 = summary["m5_means"]
    pc = summary["preference_counts"]
    kap = summary["inter_rater_kappa"]

    lines.extend(
        [
            "## 1. So sánh điểm trung bình (Thang 1–5)",
            "",
            "| Hệ thống | Legal Correctness (1–5) | Condition Completeness (1–5) | Clarity & Structure (1–5) | Phiếu ưu tiên (Win) |",
            "|---|---:|---:|---:|---:|",
            f"| M4_temporal_rag | {_f(m4['legal'])} | {_f(m4['condition'])} | {_f(m4['clarity'])} | {pc['M4']} |",
            f"| **M5_ct_legalrag** | **{_f(m5['legal'])}** | **{_f(m5['condition'])}** | **{_f(m5['clarity'])}** | **{pc['M5']}** *(Hòa: {pc['Tie']})* |",
            "",
            "## 2. Độ đồng thuận liên người chấm & Tương quan chỉ số tự động",
            "",
            f"- **Cohen's Kappa (`preferred_A_or_B_or_Tie`, N={kap['n']}):** `{_f(kap['kappa'])}` (Tỷ lệ trùng khớp trực tiếp: `{_f(kap['agreement'])}`).",
            f"- **Spearman ρ (`Human Condition Completeness` vs `Condition Coverage`, N={summary['correlation_n']}):** `{_f(summary['spearman_condition_coverage'])}`.",
            f"- **Spearman ρ (`Human Condition Completeness` vs `Answer Accuracy`, N={summary['correlation_n']}):** `{_f(summary['spearman_answer_accuracy'])}`.",
            "",
        ]
    )
    return "\n".join(lines)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute Blinded Human Eval Kappa & Spearman (P10.1)")
    parser.add_argument("--sample-csv", type=Path, default=DEFAULT_SAMPLE_CSV)
    parser.add_argument("--rater1", type=Path, default=DEFAULT_SAMPLE_CSV)
    parser.add_argument("--rater2", type=Path, default=None)
    parser.add_argument("--prepare-raters", action="store_true", help="Xuất 2 phiếu chấm ẩn blind_order")
    parser.add_argument("--summary-out", type=Path, default=DEFAULT_SUMMARY_MD)
    args = parser.parse_args()

    if args.prepare_raters:
        p1, p2 = prepare_blind_rater_sheets(args.sample_csv, EXP_DIR)
        print(f"[OK] Đã tạo 2 phiếu chấm mù độc lập:\n  - {p1}\n  - {p2}")

    sample_rows = _read_csv(args.sample_csv)
    r1_rows = _read_csv(args.rater1)
    r2_rows = _read_csv(args.rater2) if args.rater2 and args.rater2.exists() else None
    summary = evaluate_human_sheets(r1_rows, r2_rows, sample_rows=sample_rows)
    md = render_human_eval_markdown(summary)
    args.summary_out.write_text(md, encoding="utf-8")
    print(f"[OK] Đã ghi báo cáo Human Evaluation -> {args.summary_out}")
    print(
        f"     Scored: R1={summary['rater1_scored']}/{summary['total_items']} | "
        f"R2={summary['rater2_scored']}/{summary['total_items']} | Kappa={summary['inter_rater_kappa']['kappa']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
