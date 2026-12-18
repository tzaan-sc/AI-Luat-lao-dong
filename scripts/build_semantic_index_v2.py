"""P8.1 — Dựng chỉ mục Semantic Vector cho Corpus v2 bằng `gemini-embedding-001` (768-dim).

Thiết kế an toàn với trần Free Tier (`100 RPM | 30K TPM | 1K RPD`):
  - Embed toàn bộ ~1.118 Điều (Article) của 14 văn bản trong `data/processed/legal_units.jsonl`
    kèm `context_header` + nội dung rút gọn (~80–110 token/Điều → tổng ~105K token).
  - Tự động điều tiết tốc độ theo TPM, tự retry backoff nếu gặp HTTP 429 và lưu checkpoint
    định kỳ để không mất công nếu mạng gián đoạn.
  - Đầu ra: `data/processed/gemini_articles_v2.npz` (~3.4 MB, tìm kiếm < 1ms bằng NumPy).

Cách chạy:
    uv run python scripts/build_semantic_index_v2.py
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import httpx
import numpy as np

from ct_legalrag.config import get_settings
from ct_legalrag.indexing.build_bm25 import date_to_int
from ct_legalrag.retrieval.semantic_v2 import DEFAULT_EMBED_DIM, DEFAULT_EMBED_MODEL, DEFAULT_SEMANTIC_NPZ

PROJECT_ROOT = Path(__file__).resolve().parents[1]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
CHECKPOINT_PATH = PROJECT_ROOT / "data" / "processed" / ".gemini_embed_ckpt.npz"


def format_article_for_gemini(u: dict[str, Any], max_chars: int = 420) -> str:
    hdr = (u.get("context_header") or "").strip()
    txt = (u.get("text") or "").strip().replace("\n", " ")
    if len(txt) > max_chars:
        txt = txt[:max_chars]
    return f"{hdr}\n{txt}".strip()


def embed_batch_with_retry(
    client: httpx.Client,
    url: str,
    headers: dict[str, str],
    texts: list[str],
    *,
    model: str,
    dimensions: int,
    max_retries: int = 8,
) -> np.ndarray:
    for attempt in range(1, max_retries + 1):
        resp = client.post(
            url,
            headers=headers,
            json={"model": model, "input": texts, "dimensions": dimensions},
        )
        if resp.status_code == 200:
            raw_items = resp.json()["data"]
            items = [
                it
                for _, it in sorted(
                    enumerate(raw_items),
                    key=lambda pair: pair[1].get("index", pair[0]),
                )
            ]
            arr = np.asarray([it["embedding"] for it in items], dtype=np.float32)
            norms = np.linalg.norm(arr, axis=1, keepdims=True)
            norms = np.where(norms == 0, 1.0, norms)
            return arr / norms
        if resp.status_code in (429, 503):
            low = resp.text.lower()
            if "per day" in low or "per_day" in low:
                raise RuntimeError(f"Đã chạm hạn mức RPD trong ngày của {model}: {resp.text[:260]}")
            wait_s = min(65.0, 10.0 * attempt)
            print(
                f"  [RATE-LIMIT {resp.status_code}] Chờ {wait_s:.0f}s rồi thử lại (lần {attempt}/{max_retries})...",
                flush=True,
            )
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"Embedding HTTP {resp.status_code}: {resp.text[:300]}")
    raise RuntimeError("Vượt quá số lần retry 429 khi gọi Gemini Embedding API.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Gemini 768-dim Semantic Index for Corpus v2 (P8.1)")
    parser.add_argument("--model", type=str, default=DEFAULT_EMBED_MODEL, help="Tên model embedding (mặc định gemini-embedding-2)")
    parser.add_argument("--batch-size", type=int, default=32, help="Số Điều mỗi batch (mặc định 32 ~ 6K token)")
    parser.add_argument("--sleep-sec", type=float, default=14.0, help="Nghỉ giữa các batch để giữ < 30K TPM")
    parser.add_argument(
        "--include-legacy",
        action="store_true",
        help="Nhúng cả các văn bản đã hết hiệu lực trước 2021 (như BLLĐ 2012); mặc định bỏ qua để lọt trần 1.000 RPD Free Tier",
    )
    parser.add_argument("--out", type=Path, default=DEFAULT_SEMANTIC_NPZ)
    args = parser.parse_args()

    cfg = get_settings()
    if not cfg.llm_api_key or "generativelanguage.googleapis.com" not in (cfg.llm_base_url or "").lower():
        raise SystemExit("Cần cấu hình LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai và LLM_API_KEY trong .env")

    all_units = [
        json.loads(ln)
        for ln in UNITS_PATH.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    articles = [
        u
        for u in all_units
        if u.get("hierarchy_level") == "Article"
        and (args.include_legacy or u.get("effective_to") is None or str(u.get("effective_to")) >= "2021-01-01")
    ]
    unit_ids = [u["unit_id"] for u in articles]
    eff_from = np.asarray([date_to_int(u.get("effective_from"), 0) for u in articles], dtype=np.int32)
    eff_to = np.asarray([date_to_int(u.get("effective_to"), 99991231) for u in articles], dtype=np.int32)
    texts = [format_article_for_gemini(u) for u in articles]

    n = len(articles)
    vecs = np.zeros((n, DEFAULT_EMBED_DIM), dtype=np.float32)
    done_count = 0

    # Nạp checkpoint nếu lần trước đang chạy dở (khớp cả danh sách unit_ids lẫn model)
    if CHECKPOINT_PATH.exists():
        with np.load(CHECKPOINT_PATH, allow_pickle=False) as ck:
            ck_model = str(ck["model_name"].item()) if "model_name" in ck else ""
            if ck["unit_ids"].tolist() == unit_ids and ck_model == args.model:
                vecs = ck["embeddings"].astype(np.float32)
                done_count = int(ck["done_count"].item())
                print(f"[RESUME] Khôi phục checkpoint {done_count}/{n} Điều ({args.model}).", flush=True)

    url = f"{cfg.llm_base_url.rstrip('/')}/embeddings"
    headers = {"Authorization": f"Bearer {cfg.llm_api_key}", "Content-Type": "application/json"}

    t0 = time.perf_counter()
    with httpx.Client(timeout=45.0) as client:
        for start in range(done_count, n, args.batch_size):
            end = min(start + args.batch_size, n)
            batch_vecs = embed_batch_with_retry(
                client,
                url,
                headers,
                texts[start:end],
                model=args.model,
                dimensions=DEFAULT_EMBED_DIM,
            )
            vecs[start:end] = batch_vecs
            done_count = end
            dt = time.perf_counter() - t0
            print(
                f"  [EMBED:{args.model}] {done_count:4d}/{n} Điều ({done_count * 100 / n:5.1f}%) | elapsed={dt:.1f}s",
                flush=True,
            )
            np.savez_compressed(
                CHECKPOINT_PATH,
                unit_ids=np.asarray(unit_ids),
                embeddings=vecs,
                done_count=np.asarray(done_count),
                model_name=np.asarray(args.model),
            )
            if end < n and args.sleep_sec > 0:
                time.sleep(args.sleep_sec)

    np.savez_compressed(
        args.out,
        unit_ids=np.asarray(unit_ids),
        embeddings=vecs,
        eff_from=eff_from,
        eff_to=eff_to,
        model_name=np.asarray(args.model),
    )
    if CHECKPOINT_PATH.exists():
        CHECKPOINT_PATH.unlink(missing_ok=True)
    size_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"[OK] Đã lưu Semantic Index Corpus v2 ({n} Điều × {DEFAULT_EMBED_DIM}d, {args.model}, {size_mb:.2f} MB) -> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
