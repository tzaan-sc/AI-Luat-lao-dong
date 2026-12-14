"""Chỉ mục Sparse BM25 chuyên biệt cho pháp luật Việt Nam (Phase 3 — P3.1).

Tối ưu tokenizer bảo toàn nguyên vẹn định danh pháp lý:
  - Số hiệu văn bản: `45/2019/QH14`, `145/2020/NĐ-CP`, `74/2025/QH15`, `337/2025/NĐ-CP`
  - Cấu trúc điều khoản: `điều_36`, `khoản_2`, `điểm_a`, `mục_3`
  - Con số & mốc thời hạn pháp lý: `45_ngày`, `120_ngày`, `07_tháng`, `14_ngày`, `01/07/2026`
Hỗ trợ lọc hiệu lực thời gian (`event_date`) trực tiếp khi truy vấn (dùng cho M4 & M5).
"""

from __future__ import annotations

import json
import pickle
import re
import unicodedata
from pathlib import Path
from typing import Any

from rank_bm25 import BM25Okapi

PROJECT_ROOT = Path(__file__).resolve().parents[3]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
DEFAULT_BM25_PATH = PROJECT_ROOT / "data" / "processed" / "bm25_index.pkl"

# Bảo toàn cụm số hiệu văn bản, ngày tháng, Điều/Khoản/Điểm và mốc thời hạn pháp lý
DOC_CODE_RE = re.compile(r"\b\d+/\d{4}/[A-Za-zĐđ\-]+\b")
DATE_RE = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b|\b\d{4}-\d{2}-\d{2}\b")
STRUCT_RE = re.compile(r"\b(điều|khoản|điểm|mục|chương)\s+([0-9]+[a-z]?|[ivxlc]+|[a-zđ])\b", re.I)
DURATION_RE = re.compile(r"\b(\d+)\s+(ngày|tháng|năm|giờ)\b", re.I)
TOKEN_RE = re.compile(r"[a-zà-ỹ0-9_/\-]+", re.I)

VI_STOPWORDS: set[str] = {
    "là", "và", "của", "các", "những", "này", "đó", "tại", "về", "với",
    "cho", "trong", "để", "khi", "thì", "mà", "hoặc", "nhưng", "vì",
    "theo", "quy", "định", "sau", "đây", "được", "có", "bị", "do",
}


def tokenize_legal_vi(text: str, drop_stopwords: bool = False) -> list[str]:
    """Tách từ tiếng Việt bảo toàn định danh pháp lý (không phụ thuộc mô hình nặng)."""
    s = unicodedata.normalize("NFC", text).lower()

    # Bảo toàn cụm định danh đa từ thành token ghép để BM25 khớp chính xác
    extra_tokens: list[str] = []
    for m in DOC_CODE_RE.finditer(s):
        extra_tokens.append(m.group(0).replace("/", "_"))
    for m in DATE_RE.finditer(s):
        extra_tokens.append(m.group(0).replace("/", "-"))
    for m in STRUCT_RE.finditer(s):
        extra_tokens.append(f"{m.group(1).lower()}_{m.group(2).lower()}")
    for m in DURATION_RE.finditer(s):
        num = str(int(m.group(1)))  # chuẩn hóa '07 tháng' == '7 tháng'
        extra_tokens.append(f"{num}_{m.group(2).lower()}")

    # Chuẩn hóa chữ số dẫn 0 trong văn bản thường ('05 ngày' -> '5 ngày')
    s_norm = re.sub(r"\b0+(\d)\b", r"\1", s)
    base_tokens = [tok for tok in TOKEN_RE.findall(s_norm) if len(tok) > 1 or tok.isdigit()]
    if drop_stopwords:
        base_tokens = [t for t in base_tokens if t not in VI_STOPWORDS]

    return base_tokens + extra_tokens


def date_to_int(date_str: str | None, default_open: int = 99991231) -> int:
    if not date_str:
        return default_open
    return int(date_str.replace("-", ""))


class LegalBM25Index:
    """Chỉ mục BM25 cho `legal_units.jsonl` có hỗ trợ lọc hiệu lực theo ngày."""

    def __init__(
        self,
        bm25: BM25Okapi,
        unit_ids: list[str],
        metadata: list[dict[str, Any]],
    ) -> None:
        self.bm25 = bm25
        self.unit_ids = unit_ids
        self.metadata = metadata
        self._id_to_idx = {uid: i for i, uid in enumerate(unit_ids)}

    @classmethod
    def build_from_jsonl(cls, units_path: Path = UNITS_PATH) -> LegalBM25Index:
        units = [
            json.loads(ln)
            for ln in units_path.read_text(encoding="utf-8").splitlines()
            if ln.strip()
        ]
        corpus_tokens: list[list[str]] = []
        unit_ids: list[str] = []
        metadata: list[dict[str, Any]] = []

        for u in units:
            combined = f"{u.get('context_header', '')}\n{u['text']}"
            corpus_tokens.append(tokenize_legal_vi(combined))
            unit_ids.append(u["unit_id"])
            metadata.append(
                {
                    "unit_id": u["unit_id"],
                    "doc_code": u["doc_code"],
                    "version_tag": u["version_tag"],
                    "hierarchy_level": u["hierarchy_level"],
                    "article_number": u["article_number"],
                    "effective_from": u["effective_from"],
                    "effective_to": u["effective_to"],
                    "effective_from_int": date_to_int(u["effective_from"], 0),
                    "effective_to_int": date_to_int(u["effective_to"], 99991231),
                    "status": u["status"],
                    "context_header": u.get("context_header", ""),
                    "text": u["text"],
                }
            )

        bm25 = BM25Okapi(corpus_tokens)
        return cls(bm25=bm25, unit_ids=unit_ids, metadata=metadata)

    def save(self, out_path: Path = DEFAULT_BM25_PATH) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("wb") as f:
            pickle.dump(
                {"bm25": self.bm25, "unit_ids": self.unit_ids, "metadata": self.metadata},
                f,
                protocol=pickle.HIGHEST_PROTOCOL,
            )
        return out_path

    @classmethod
    def load(cls, path: Path = DEFAULT_BM25_PATH) -> LegalBM25Index:
        with path.open("rb") as f:
            data = pickle.load(f)
        return cls(bm25=data["bm25"], unit_ids=data["unit_ids"], metadata=data["metadata"])

    def search(
        self,
        query: str,
        top_k: int = 20,
        event_date: str | None = None,
        doc_codes: set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Truy vấn BM25; nếu truyền `event_date` (YYYY-MM-DD) sẽ chỉ trả điều khoản còn hiệu lực."""
        q_tokens = tokenize_legal_vi(query)
        scores = self.bm25.get_scores(q_tokens)
        t_int = date_to_int(event_date) if event_date else None

        scored: list[tuple[float, int]] = []
        for idx, score in enumerate(scores):
            if score <= 0.0:
                continue
            meta = self.metadata[idx]
            if t_int is not None:
                if not (meta["effective_from_int"] <= t_int <= meta["effective_to_int"]):
                    continue
            if doc_codes and meta["doc_code"] not in doc_codes:
                continue
            scored.append((float(score), idx))

        scored.sort(key=lambda x: x[0], reverse=True)
        results: list[dict[str, Any]] = []
        for rank, (score, idx) in enumerate(scored[:top_k], start=1):
            item = dict(self.metadata[idx])
            item["score"] = score
            item["rank"] = rank
            results.append(item)
        return results
