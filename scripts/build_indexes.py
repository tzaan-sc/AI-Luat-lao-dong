"""CLI dựng tầng Indexing dùng chung cho Phase 3 (P3.1): BM25 tiếng Việt & Qdrant BGE-M3.

Cách chạy:
    uv run python scripts/build_indexes.py --bm25-only
    uv run python scripts/build_indexes.py --embeddings-npy data/processed/embeddings_bge_m3.npy
    uv run python scripts/build_indexes.py --use-remote-embedder
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from ct_legalrag.config import get_settings
from ct_legalrag.indexing.build_bm25 import (
    DEFAULT_BM25_PATH,
    UNITS_PATH,
    LegalBM25Index,
)
from ct_legalrag.indexing.build_vector_index import (
    DEFAULT_EMBEDDINGS_NPY,
    embed_texts_local,
    embed_texts_remote,
    format_unit_for_embedding,
    load_legal_units_list,
    upsert_units_to_qdrant,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build BM25 & Qdrant BGE-M3 indexes (P3.1)")
    parser.add_argument("--bm25-only", action="store_true", help="Chỉ dựng chỉ mục BM25")
    parser.add_argument(
        "--embeddings-npy",
        type=Path,
        default=None,
        help="File .npy embedding BGE-M3 đã tính sẵn trên Kaggle GPU",
    )
    parser.add_argument(
        "--use-remote-embedder",
        action="store_true",
        help="Gọi API /v1/embeddings trên Kaggle GPU server (EMBEDDER_BASE_URL hoặc LLM_BASE_URL)",
    )
    parser.add_argument(
        "--local-cpu",
        action="store_true",
        help="Fallback tính BGE-M3 trực tiếp trên máy local",
    )
    args = parser.parse_args()

    # 1. Dựng BM25 (luôn rất nhanh ~1.5 giây)
    bm25_idx = LegalBM25Index.build_from_jsonl(UNITS_PATH)
    bm25_idx.save(DEFAULT_BM25_PATH)
    print(f"[OK] Đã dựng BM25 index ({len(bm25_idx.unit_ids):,} đơn vị) -> {DEFAULT_BM25_PATH}")

    # Kiểm thử nhanh 3 truy vấn mẫu BM25
    sample_queries = [
        ("Điều 36 báo trước 45 ngày đơn phương chấm dứt", "2026-05-01"),
        ("thời hạn báo trước 120 ngày ngành nghề đặc thù tổ lái tàu bay", "2026-05-01"),
        ("nghỉ thai sản sinh con thứ hai 07 tháng", "2026-08-01"),
    ]
    for q, dt in sample_queries:
        top3 = [r["unit_id"] for r in bm25_idx.search(q, top_k=3, event_date=dt)]
        print(f"  [BM25 @ {dt}] '{q[:42]}...' -> {top3}")

    if args.bm25_only:
        return 0

    # 2. Tạo / nạp embedding BGE-M3 & Upsert vào Qdrant
    settings = get_settings()
    units = load_legal_units_list(UNITS_PATH)
    texts = [format_unit_for_embedding(u) for u in units]

    npy_path = args.embeddings_npy or (
        DEFAULT_EMBEDDINGS_NPY if DEFAULT_EMBEDDINGS_NPY.exists() else None
    )
    if npy_path and npy_path.exists():
        print(f"[INFO] Nạp ma trận embedding có sẵn từ {npy_path}...")
        embeddings = np.load(npy_path)
    elif args.use_remote_embedder:
        base_url = settings.embedder_base_url or settings.llm_base_url
        print(f"[INFO] Đang gọi BGE-M3 remote tại {base_url}/embeddings cho {len(texts):,} đơn vị...")
        embeddings = embed_texts_remote(
            texts,
            base_url=base_url,
            api_key=settings.llm_api_key,
            model_name=settings.embedding_model,
        )
        np.save(DEFAULT_EMBEDDINGS_NPY, embeddings)
        print(f"[OK] Đã cache embedding tại {DEFAULT_EMBEDDINGS_NPY}")
    elif args.local_cpu:
        print(f"[INFO] Đang tính BGE-M3 trên máy local ({settings.embedding_device})...")
        embeddings = embed_texts_local(
            texts, model_name=settings.embedding_model, device=settings.embedding_device
        )
        np.save(DEFAULT_EMBEDDINGS_NPY, embeddings)
    else:
        print(
            "[WARN] Chưa tìm thấy data/processed/embeddings_bge_m3.npy.\n"
            "  Hãy chạy Kaggle embedding kernel (hoặc truyền --use-remote-embedder / --local-cpu)."
        )
        return 1

    info = upsert_units_to_qdrant(units, embeddings, settings=settings, recreate=True)
    print(f"[OK] Đã nạp Qdrant: {info}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
