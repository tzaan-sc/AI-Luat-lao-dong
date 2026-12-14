"""Nạp & truy vấn Vector Index trên Qdrant với BGE-M3 + Temporal Payload Index (Phase 3 — P3.1).

Hỗ trợ 3 nguồn tạo embedding `BAAI/bge-m3` (1024 chiều, chuẩn hóa L2):
  1. Nạp nhanh từ file `.npy` đã tính sẵn trên Kaggle GPU (`--embeddings-npy data/processed/embeddings_bge_m3.npy`)
  2. Gọi API `/v1/embeddings` của Kaggle GPU server (`EMBEDDER_BASE_URL` trong `.env`)
  3. Fallback chạy trực tiếp `sentence-transformers` trên máy local (nếu đã cài extra `retrieval`)
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import httpx
import numpy as np
from qdrant_client import QdrantClient, models

from ct_legalrag.config import Settings, get_settings
from ct_legalrag.indexing.build_bm25 import date_to_int

PROJECT_ROOT = Path(__file__).resolve().parents[3]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
DEFAULT_EMBEDDINGS_NPY = PROJECT_ROOT / "data" / "processed" / "embeddings_bge_m3.npy"
VECTOR_DIM = 1024


def load_legal_units_list(path: Path = UNITS_PATH) -> list[dict[str, Any]]:
    return [
        json.loads(ln)
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]


def format_unit_for_embedding(unit: dict[str, Any]) -> str:
    header = unit.get("context_header") or ""
    return f"{header}\n{unit['text']}".strip()


def unit_id_to_uuid(unit_id: str) -> str:
    """Ánh xạ tất định unit_id -> UUID5 để làm point ID duy nhất trên Qdrant."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"ct-legalrag:{unit_id}"))


def embed_texts_remote(
    texts: list[str],
    base_url: str,
    api_key: str = "",
    model_name: str = "BAAI/bge-m3",
    batch_size: int = 64,
    timeout: float = 120.0,
) -> np.ndarray:
    """Gọi OpenAI-compatible `/embeddings` endpoint (chạy trên Kaggle GPU server)."""
    url = base_url.rstrip("/") + "/embeddings"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    all_vecs: list[list[float]] = []
    with httpx.Client(timeout=timeout) as client:
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            resp = client.post(url, headers=headers, json={"model": model_name, "input": batch})
            resp.raise_for_status()
            data = resp.json()["data"]
            data.sort(key=lambda x: x["index"])
            all_vecs.extend(item["embedding"] for item in data)

    arr = np.asarray(all_vecs, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return arr / norms


def embed_texts_local(
    texts: list[str],
    model_name: str = "BAAI/bge-m3",
    device: str = "cpu",
    batch_size: int = 16,
) -> np.ndarray:
    """Fallback tính embedding trên máy local (chỉ dùng khi đã cài `sentence-transformers`)."""
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name, device=device)
    vecs = model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    return np.asarray(vecs, dtype=np.float32)


def ensure_qdrant_collection(
    client: QdrantClient,
    collection_name: str,
    vector_dim: int = VECTOR_DIM,
    recreate: bool = False,
) -> None:
    exists = client.collection_exists(collection_name)
    if exists and recreate:
        client.delete_collection(collection_name)
        exists = False

    if not exists:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=vector_dim,
                distance=models.Distance.COSINE,
            ),
        )

    # Payload indexes cho lọc hiệu lực thời gian (< 5ms) và lọc văn bản/cấp bậc
    for field_name, schema in [
        ("effective_from_int", models.PayloadSchemaType.INTEGER),
        ("effective_to_int", models.PayloadSchemaType.INTEGER),
        ("doc_code", models.PayloadSchemaType.KEYWORD),
        ("hierarchy_level", models.PayloadSchemaType.KEYWORD),
        ("status", models.PayloadSchemaType.KEYWORD),
        ("unit_id", models.PayloadSchemaType.KEYWORD),
    ]:
        client.create_payload_index(
            collection_name=collection_name,
            field_name=field_name,
            field_schema=schema,
        )


def upsert_units_to_qdrant(
    units: list[dict[str, Any]],
    embeddings: np.ndarray,
    *,
    settings: Settings | None = None,
    recreate: bool = True,
    batch_size: int = 256,
) -> dict[str, Any]:
    if len(units) != len(embeddings):
        raise ValueError(f"Lệch số lượng: {len(units)} units vs {len(embeddings)} embeddings.")

    cfg = settings or get_settings()
    client = QdrantClient(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key or None)
    ensure_qdrant_collection(
        client,
        cfg.qdrant_collection_name,
        vector_dim=int(embeddings.shape[1]),
        recreate=recreate,
    )

    for start in range(0, len(units), batch_size):
        end = min(start + batch_size, len(units))
        points = []
        for idx in range(start, end):
            u = units[idx]
            payload = {
                "unit_id": u["unit_id"],
                "parent_unit_id": u.get("parent_unit_id"),
                "doc_code": u["doc_code"],
                "doc_title": u["doc_title"],
                "version_tag": u["version_tag"],
                "hierarchy_level": u["hierarchy_level"],
                "article_number": u["article_number"],
                "article_title": u.get("article_title"),
                "clause_number": u.get("clause_number"),
                "point_label": u.get("point_label"),
                "effective_from": u["effective_from"],
                "effective_to": u["effective_to"],
                "effective_from_int": date_to_int(u["effective_from"], 0),
                "effective_to_int": date_to_int(u["effective_to"], 99991231),
                "status": u["status"],
                "topic_tags": u.get("topic_tags", []),
                "context_header": u.get("context_header", ""),
                "text": u["text"],
            }
            points.append(
                models.PointStruct(
                    id=unit_id_to_uuid(u["unit_id"]),
                    vector=embeddings[idx].tolist(),
                    payload=payload,
                )
            )
        client.upsert(collection_name=cfg.qdrant_collection_name, points=points, wait=True)

    info = client.get_collection(cfg.qdrant_collection_name)
    return {
        "collection": cfg.qdrant_collection_name,
        "points_count": info.points_count,
        "vector_dim": int(embeddings.shape[1]),
    }


def search_qdrant(
    query_vector: list[float],
    *,
    top_k: int = 20,
    event_date: str | None = None,
    doc_codes: list[str] | None = None,
    client: QdrantClient | None = None,
    settings: Settings | None = None,
) -> list[dict[str, Any]]:
    """Truy vấn vector Qdrant, hỗ trợ Temporal Range Filter tại `event_date`."""
    cfg = settings or get_settings()
    qc = client or QdrantClient(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key or None)

    must_conditions: list[models.Condition] = []
    if event_date:
        t_int = date_to_int(event_date)
        must_conditions.append(
            models.FieldCondition(key="effective_from_int", range=models.Range(lte=t_int))
        )
        must_conditions.append(
            models.FieldCondition(key="effective_to_int", range=models.Range(gte=t_int))
        )
    if doc_codes:
        must_conditions.append(
            models.FieldCondition(key="doc_code", match=models.MatchAny(any=doc_codes))
        )

    q_filter = models.Filter(must=must_conditions) if must_conditions else None
    hits = qc.query_points(
        collection_name=cfg.qdrant_collection_name,
        query=query_vector,
        query_filter=q_filter,
        limit=top_k,
        with_payload=True,
    ).points

    results: list[dict[str, Any]] = []
    for rank, pt in enumerate(hits, start=1):
        item = dict(pt.payload or {})
        item["score"] = float(pt.score)
        item["rank"] = rank
        results.append(item)
    return results
