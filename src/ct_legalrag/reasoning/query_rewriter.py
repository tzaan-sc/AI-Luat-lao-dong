"""Contextual Query Rewriting cho hội thoại pháp lý nhiều lượt (Phase 8 — P8.2).

Giúp hội thoại 3–10 lượt giữ nguyên đầy đủ chủ thể, loại hợp đồng, mốc ngày và tình tiết đã nêu
ở các lượt trước mà không bị trôi ngữ cảnh hoặc bị nhiễu khi người dùng đổi sang chủ đề hoàn toàn mới.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient

logger = logging.getLogger(__name__)

SYSTEM_PROMPT_REWRITE = """Bạn là bộ viết lại câu hỏi theo ngữ cảnh hội thoại Pháp luật Lao động Việt Nam.
Nhiệm vụ: Dựa trên LỊCH SỬ HỘI THOẠI và CÂU HỎI MỚI NHẤT của người dùng, hãy viết lại câu hỏi mới nhất thành MỘT câu hỏi độc lập, đầy đủ ngữ cảnh (giữ nguyên loại hợp đồng, mốc thời gian, chủ thể, tình tiết liên quan từ các lượt trước nếu câu mới là hỏi nối tiếp hoặc bổ sung thông tin).
- Nếu câu hỏi mới nhất đã chuyển sang một chủ đề/tình huống HOÀN TOÀN MỚI không liên quan lịch sử trước, hãy giữ nguyên câu hỏi mới nhất (KHÔNG ghép ép tình tiết cũ).
- Trả về DUY NHẤT 1 JSON: {"rewritten_query": "...", "is_followup": true/false}"""

_FOLLOWUP_CUES = (
    "vậy ",
    "thế ",
    "còn ",
    "trường hợp trên",
    "tình huống trên",
    "như vậy",
    "như trên",
    "bổ sung",
    "công ty đó",
    "nhân viên đó",
    "anh ấy",
    "chị ấy",
    "người đó",
    "nếu không",
    "nếu có",
    "nếu công ty",
    "nếu tôi",
    "hậu quả",
    "bồi thường",
    "thời hiệu",
    "mức phạt",
    "trình tự",
    "thủ tục",
)


def _needs_contextual_rewrite(query: str) -> bool:
    q_low = query.strip().lower()
    if len(q_low) < 110:
        return True
    return any(cue in q_low for cue in _FOLLOWUP_CUES)


def rewrite_conversational_query(
    current_query: str,
    conversation_history: list[dict[str, str]],
    *,
    llm_client: UnifiedKaggleAIClient | None = None,
    use_llm: bool = True,
) -> tuple[str, bool]:
    """Trả về `(effective_query, was_rewritten)`.

    - Lượt đầu tiên (`conversation_history` rỗng): trả thẳng `current_query`, không tốn độ trễ.
    - Lượt nối tiếp: dùng LLM viết lại ngắn gọn nếu `use_llm=True`; nếu offline hoặc lỗi, dùng
      bộ ghép ngữ cảnh tất định an toàn.
    """
    q = current_query.strip()
    valid_hist = [
        {"role": t.get("role", "user"), "content": (t.get("content") or "").strip()}
        for t in conversation_history[-6:]
        if (t.get("content") or "").strip()
    ]
    if not valid_hist:
        return q, False

    if use_llm and llm_client is not None and _needs_contextual_rewrite(q):
        hist_lines = []
        for turn in valid_hist:
            who = "Người dùng" if turn["role"] == "user" else "Trợ lý"
            hist_lines.append(f"- {who}: {turn['content'][:420]}")
        user_prompt = (
            "LỊCH SỬ HỘI THOẠI GẦN ĐÂY:\n"
            + "\n".join(hist_lines)
            + f"\n\nCÂU HỎI MỚI NHẤT CỦA NGƯỜI DÙNG:\n{q}\n\nTrả về JSON chuẩn:"
        )
        try:
            res: dict[str, Any] = llm_client.chat_json(
                SYSTEM_PROMPT_REWRITE,
                user_prompt,
                temperature=0.0,
                max_tokens=260,
            )
            parsed = res.get("parsed") or {}
            rewritten = str(parsed.get("rewritten_query") or "").strip()
            is_fu = bool(parsed.get("is_followup", True))
            if rewritten and len(rewritten) >= 8:
                return rewritten, is_fu and (rewritten != q)
        except Exception as exc:
            logger.warning("Contextual query rewrite failed, using deterministic merge: %s", exc)

    # Fallback tất định an toàn: chỉ ghép các lượt người dùng trước nếu câu mới có dấu hiệu nối tiếp
    prev_user_msgs = [t["content"] for t in valid_hist if t["role"] == "user"]
    if not prev_user_msgs:
        return q, False
    if _needs_contextual_rewrite(q) or not re.search(r"20\d{2}|điều\s+\d+|hợp đồng", q.lower()):
        merged = "\n".join(prev_user_msgs[-2:] + [q])
        return merged, True
    return q, False
