"""Tầng Semantic Vector Search gọn nhẹ cho Web Local dùng `gemini-embedding-001` (Phase 8 — P8.1).

Thiết kế tối ưu cho máy cá nhân 16 GB RAM không có GPU NVIDIA:
  - Dựng 1 lần ma trận vector `768-dim` chuẩn hóa L2 cho toàn bộ Điều (Article) của Corpus v2
    vào `data/processed/gemini_articles_v2.npz` (~3.4 MB).
  - Khi người dùng truy vấn: chỉ gọi 1 request `/embeddings` (~0.2–0.5s, 0 MB RAM local, có LRU cache 64 câu),
    nhân chấm NumPy (< 1ms) kèm Temporal Filter (`effective_from <= event_date <= effective_to`).
  - Hỗ trợ tìm trúng điều luật ngay cả với diễn đạt đời thường ("sếp đuổi khéo", "ép viết đơn").
"""

from __future__ import annotations

import logging
from collections import OrderedDict
from pathlib import Path
from typing import Any

import httpx
import numpy as np

from ct_legalrag.config import Settings, get_settings
from ct_legalrag.indexing.build_bm25 import date_to_int

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SEMANTIC_NPZ = PROJECT_ROOT / "data" / "processed" / "gemini_articles_v2.npz"
DEFAULT_EMBED_MODEL = "gemini-embedding-001"
DEFAULT_EMBED_DIM = 768


class GeminiSemanticIndex:
    """Chỉ mục Semantic Vector in-memory (NumPy float32) có nhận thức thời gian hiệu lực."""

    def __init__(
        self,
        unit_ids: list[str],
        embeddings: np.ndarray,
        eff_from: np.ndarray,
        eff_to: np.ndarray,
        unit_map: dict[str, dict[str, Any]],
        *,
        settings: Settings | None = None,
        model_name: str = DEFAULT_EMBED_MODEL,
        dimensions: int = DEFAULT_EMBED_DIM,
    ) -> None:
        self.unit_ids = unit_ids
        self.embeddings = embeddings.astype(np.float32, copy=False)
        self.eff_from = eff_from.astype(np.int32, copy=False)
        self.eff_to = eff_to.astype(np.int32, copy=False)
        self.unit_map = unit_map
        self.cfg = settings or get_settings()
        self.model_name = model_name
        self.dimensions = dimensions
        self._query_cache: OrderedDict[str, np.ndarray] = OrderedDict()

    @classmethod
    def load_if_exists(
        cls,
        unit_map: dict[str, dict[str, Any]],
        *,
        npz_path: Path = DEFAULT_SEMANTIC_NPZ,
        settings: Settings | None = None,
    ) -> GeminiSemanticIndex | None:
        if not npz_path.exists():
            return None
        try:
            data = np.load(npz_path, allow_pickle=False)
            uids = [str(x) for x in data["unit_ids"].tolist()]
            vecs = data["embeddings"]
            ef = data["eff_from"]
            et = data["eff_to"]
            model = str(data["model_name"].item()) if "model_name" in data else DEFAULT_EMBED_MODEL
            dim = int(vecs.shape[1])
            return cls(
                uids,
                vecs,
                ef,
                et,
                unit_map,
                settings=settings,
                model_name=model,
                dimensions=dim,
            )
        except Exception as exc:
            logger.warning("Không nạp được semantic index %s: %s", npz_path, exc)
            return None

    def _is_google_endpoint(self) -> bool:
        base = (self.cfg.llm_base_url or "").lower()
        return "generativelanguage.googleapis.com" in base and bool(self.cfg.llm_api_key)

    def embed_query(self, query: str) -> np.ndarray | None:
        key = query.strip()
        if not key:
            return None
        if key in self._query_cache:
            self._query_cache.move_to_end(key)
            return self._query_cache[key]
        if not self._is_google_endpoint():
            return None

        base = self.cfg.llm_base_url.rstrip("/")
        try:
            resp = httpx.post(
                f"{base}/embeddings",
                headers={
                    "Authorization": f"Bearer {self.cfg.llm_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model_name,
                    "input": [key[:2000]],
                    "dimensions": self.dimensions,
                },
                timeout=12.0,
            )
            if resp.status_code != 200:
                logger.warning("Gemini embedding HTTP %s: %s", resp.status_code, resp.text[:160])
                return None
            vec = np.asarray(resp.json()["data"][0]["embedding"], dtype=np.float32)
            norm = float(np.linalg.norm(vec))
            if norm > 0:
                vec = vec / norm
            self._query_cache[key] = vec
            if len(self._query_cache) > 64:
                self._query_cache.popitem(last=False)
            return vec
        except Exception as exc:
            logger.warning("Gemini query embedding failed: %s", exc)
            return None

    def search(
        self,
        query: str,
        *,
        top_k: int = 12,
        event_date: str | None = None,
    ) -> list[dict[str, Any]]:
        """Tìm Top-K Điều (Article) gần nghĩa nhất có lọc hiệu lực theo `event_date`."""
        qvec = self.embed_query(query)
        if qvec is None or len(self.unit_ids) == 0:
            return []

        scores = self.embeddings @ qvec
        if event_date is not None:
            t_int = date_to_int(event_date)
            mask = (self.eff_from <= t_int) & (self.eff_to >= t_int)
            scores = np.where(mask, scores, -1e9)

        k = min(top_k, len(self.unit_ids))
        top_idx = np.argpartition(scores, -k)[-k:]
        top_idx = top_idx[np.argsort(scores[top_idx])[::-1]]

        out: list[dict[str, Any]] = []
        for rank, idx in enumerate(top_idx, start=1):
            sc = float(scores[int(idx)])
            if sc <= -1e8:
                continue
            uid = self.unit_ids[int(idx)]
            u = self.unit_map.get(uid)
            if u is None:
                continue
            d = dict(u)
            d["score"] = sc
            d["rank"] = rank
            out.append(d)
        return out
