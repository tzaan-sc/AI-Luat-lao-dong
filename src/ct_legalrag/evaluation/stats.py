"""Kiểm định ý nghĩa thống kê Paired Bootstrap Resampling (Phase 5 — P5.3).

Triển khai chuẩn theo `configs/experiment.yaml`:
  - `method`: paired_bootstrap
  - `n_resamples`: 10,000
  - `alpha`: 0.05
  - `seed`: 42
"""

from __future__ import annotations

from typing import Any

import numpy as np


def paired_bootstrap_test(
    scores_a: list[float],
    scores_b: list[float],
    *,
    n_resamples: int = 10_000,
    seed: int = 42,
) -> dict[str, float | str | int]:
    """Kiểm định Paired Bootstrap hai phía so sánh hệ thống A (M5) với hệ thống B (baseline/ablation).

    Trả về:
      - `mean_a`, `mean_b`, `delta` (`mean_a - mean_b`)
      - `ci95_low`, `ci95_high`: khoảng tin cậy 95% của hiệu số `delta`
      - `p_value`: giá trị p hai phía theo phân phối bootstrap
      - `significance`: `***` (p<0.001), `**` (p<0.01), `*` (p<0.05), `ns` (không có ý nghĩa)
    """
    a = np.asarray(scores_a, dtype=np.float64)
    b = np.asarray(scores_b, dtype=np.float64)
    if a.shape != b.shape or len(a) == 0:
        raise ValueError(f"Invalid paired arrays: {a.shape} vs {b.shape}")

    n = len(a)
    diffs = a - b
    obs_delta = float(diffs.mean())

    rng = np.random.default_rng(seed)
    # Vectorized chunked resampling để chạy 10,000 lần trong <0.05s và ít RAM
    boot_deltas = np.empty(n_resamples, dtype=np.float64)
    chunk = 2000
    for start in range(0, n_resamples, chunk):
        sz = min(chunk, n_resamples - start)
        idx = rng.integers(0, n, size=(sz, n))
        boot_deltas[start : start + sz] = diffs[idx].mean(axis=1)

    ci_low, ci_high = np.percentile(boot_deltas, [2.5, 97.5])

    # Two-sided paired bootstrap p-value (centered null distribution)
    centered = boot_deltas - obs_delta
    p_val = float((np.abs(centered) >= abs(obs_delta) - 1e-12).mean())
    if obs_delta == 0.0:
        p_val = 1.0

    if p_val < 0.001:
        sig = "***"
    elif p_val < 0.01:
        sig = "**"
    elif p_val < 0.05:
        sig = "*"
    else:
        sig = "ns"

    return {
        "n": int(n),
        "mean_a": round(float(a.mean()), 4),
        "mean_b": round(float(b.mean()), 4),
        "delta": round(obs_delta, 4),
        "ci95_low": round(float(ci_low), 4),
        "ci95_high": round(float(ci_high), 4),
        "p_value": round(p_val, 5),
        "significance": sig,
    }


def extract_paired_metric_vectors(
    preds_a: list[dict[str, Any]],
    preds_b: list[dict[str, Any]],
    metric_name: str,
) -> tuple[list[float], list[float]]:
    """Trích xuất 2 vector điểm ghép cặp theo đúng `id` (bỏ qua câu `None` ở cả 2 hệ thống)."""
    map_a = {r["id"]: r["metrics"].get(metric_name) for r in preds_a}
    map_b = {r["id"]: r["metrics"].get(metric_name) for r in preds_b}
    common_ids = sorted(set(map_a) & set(map_b))

    vec_a: list[float] = []
    vec_b: list[float] = []
    for qid in common_ids:
        va, vb = map_a[qid], map_b[qid]
        if va is None or vb is None:
            continue
        vec_a.append(float(va))
        vec_b.append(float(vb))
    return vec_a, vec_b
