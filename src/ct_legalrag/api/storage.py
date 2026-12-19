"""Lưu trữ bền vững SQLite cho phiên tư vấn & phản hồi người dùng (Phase 9 — P9.3).

Sử dụng `sqlite3` tích hợp sẵn của Python (không cần thư viện ngoài).
Tệp DB mặc định: `data/app_state.db` (đã có trong `.gitignore` qua quy tắc `*.db`).
"""

from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
import uuid
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB_PATH = Path(os.environ.get("CT_APP_DB_PATH") or (PROJECT_ROOT / "data" / "app_state.db"))


class AppStateStore:
    """Kho lưu trữ SQLite nhẹ, an toàn đa luồng cho Sessions & User Feedback."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    pinned INTEGER NOT NULL DEFAULT 0,
                    created_at INTEGER NOT NULL,
                    updated_at INTEGER NOT NULL,
                    messages_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_sessions_updated
                    ON sessions (pinned DESC, updated_at DESC);

                CREATE TABLE IF NOT EXISTS feedback (
                    id TEXT PRIMARY KEY,
                    session_id TEXT,
                    message_id TEXT NOT NULL,
                    query_text TEXT NOT NULL,
                    verdict TEXT,
                    rating TEXT NOT NULL CHECK (rating IN ('up', 'down')),
                    reason TEXT,
                    note TEXT,
                    created_at INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_feedback_created
                    ON feedback (created_at DESC);
                """
            )

    # ------------------------------------------------------------------
    # Sessions CRUD
    # ------------------------------------------------------------------

    def list_sessions(self, limit: int = 80) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, pinned, created_at, updated_at, messages_json
                FROM sessions
                ORDER BY pinned DESC, updated_at DESC
                LIMIT ?
                """,
                (max(1, min(limit, 200)),),
            ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            try:
                msgs = json.loads(r["messages_json"])
            except Exception:
                msgs = []
            out.append(
                {
                    "id": r["id"],
                    "title": r["title"],
                    "pinned": bool(r["pinned"]),
                    "createdAt": int(r["created_at"]),
                    "updatedAt": int(r["updated_at"]),
                    "messages": msgs if isinstance(msgs, list) else [],
                }
            )
        return out

    def upsert_session(self, payload: dict[str, Any]) -> dict[str, Any]:
        now_ms = int(time.time() * 1000)
        sid = str(payload["id"]).strip()
        title = str(payload.get("title") or "Phiên tư vấn mới").strip()[:160]
        pinned = 1 if payload.get("pinned") else 0
        created_at = int(payload.get("createdAt") or now_ms)
        updated_at = int(payload.get("updatedAt") or now_ms)
        messages = payload.get("messages") or []
        messages_json = json.dumps(messages, ensure_ascii=False)

        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions (id, title, pinned, created_at, updated_at, messages_json)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    pinned = excluded.pinned,
                    updated_at = excluded.updated_at,
                    messages_json = excluded.messages_json
                """,
                (sid, title, pinned, created_at, updated_at, messages_json),
            )
        return {
            "id": sid,
            "title": title,
            "pinned": bool(pinned),
            "createdAt": created_at,
            "updatedAt": updated_at,
            "messages": messages,
        }

    def delete_session(self, session_id: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # User Feedback (👍 / 👎) & Stats
    # ------------------------------------------------------------------

    def record_feedback(
        self,
        *,
        session_id: str | None,
        message_id: str,
        query_text: str,
        verdict: str | None,
        rating: str,
        reason: str | None = None,
        note: str | None = None,
    ) -> dict[str, Any]:
        fid = f"fb_{uuid.uuid4().hex[:12]}"
        now_ms = int(time.time() * 1000)
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO feedback (id, session_id, message_id, query_text, verdict, rating, reason, note, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fid,
                    session_id,
                    message_id,
                    query_text[:1000],
                    verdict,
                    rating,
                    (reason or "").strip()[:120] or None,
                    (note or "").strip()[:500] or None,
                    now_ms,
                ),
            )
        return {
            "id": fid,
            "session_id": session_id,
            "message_id": message_id,
            "rating": rating,
            "reason": reason,
            "note": note,
            "created_at": now_ms,
        }

    def get_feedback_stats(self) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN rating = 'up' THEN 1 ELSE 0 END) AS up_count,
                    SUM(CASE WHEN rating = 'down' THEN 1 ELSE 0 END) AS down_count
                FROM feedback
                """
            ).fetchone()
            reason_rows = conn.execute(
                """
                SELECT reason, COUNT(*) AS cnt
                FROM feedback
                WHERE rating = 'down' AND reason IS NOT NULL AND reason != ''
                GROUP BY reason
                ORDER BY cnt DESC
                LIMIT 8
                """
            ).fetchall()

        total = int(row["total"] or 0)
        up = int(row["up_count"] or 0)
        down = int(row["down_count"] or 0)
        rate = round((up / total) * 100.0, 1) if total > 0 else 0.0
        return {
            "total": total,
            "up_count": up,
            "down_count": down,
            "satisfaction_rate": rate,
            "top_reasons": [{"reason": r["reason"], "count": int(r["cnt"])} for r in reason_rows],
        }


_STORE_SINGLETON: AppStateStore | None = None


def get_store() -> AppStateStore:
    global _STORE_SINGLETON
    if _STORE_SINGLETON is None:
        _STORE_SINGLETON = AppStateStore()
    return _STORE_SINGLETON
