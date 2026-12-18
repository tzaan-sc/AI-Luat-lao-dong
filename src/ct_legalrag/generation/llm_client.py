"""Client thống nhất gọi Qwen3-4B, BGE-M3 Embeddings & BGE-Reranker trên Kaggle GPU server."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

import httpx
from openai import OpenAI

from ct_legalrag.config import Settings, get_settings

logger = logging.getLogger(__name__)

THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", flags=re.S | re.I)
JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", flags=re.S | re.I)


def strip_qwen_think(text: str) -> str:
    """Loại bỏ thẻ `<think>...</think>` của Qwen3 để lấy phần trả lời/JSON sạch."""
    return THINK_BLOCK_RE.sub("", text or "").strip()


def _recover_truncated_json(text: str) -> dict[str, Any]:
    """Khôi phục các trường hoàn chỉnh từ JSON bị cắt cụt do chạm `max_tokens`."""
    idx = text.find("{")
    if idx == -1:
        return {}
    s = text[idx:]
    recovered: dict[str, Any] = {}

    for key in ("preliminary_verdict", "predicted_verdict"):
        m = re.search(rf'"{key}"\s*:\s*"([A-Z_]+)"', s)
        if m:
            recovered[key] = m.group(1)

    m_cits = re.search(r'"cited_unit_ids"\s*:\s*\[([^\]]*)\]', s, flags=re.S)
    if m_cits:
        recovered["cited_unit_ids"] = re.findall(r'"([^"]+)"', m_cits.group(1))

    for arr_key in ("checked_conditions", "checked_exceptions"):
        m_arr = re.search(rf'"{arr_key}"\s*:\s*\[(.*?)(?:\]\s*,|\Z)', s, flags=re.S)
        if m_arr:
            objs: list[dict[str, Any]] = []
            for om in re.finditer(r"\{[^{}]+\}", m_arr.group(1)):
                try:
                    item = json.loads(om.group(0))
                    if isinstance(item, dict):
                        objs.append(item)
                except json.JSONDecodeError:
                    continue
            if objs:
                recovered[arr_key] = objs

    m_mq = re.search(r'"missing_info_questions"\s*:\s*\[([^\]]*)\]', s, flags=re.S)
    if m_mq:
        recovered["missing_info_questions"] = re.findall(r'"([^"]+)"', m_mq.group(1))

    m_ans = re.search(r'"answer_text"\s*:\s*"(.*)', s, flags=re.S)
    if m_ans:
        val = re.sub(r'"\s*\}\s*$', "", m_ans.group(1))
        val = val.replace("\\n", "\n").replace('\\"', '"').strip()
        if len(val) > 20:
            recovered["answer_text"] = val

    return recovered


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON an toàn từ phản hồi LLM (chịu markdown fence, text bọc ngoài và JSON bị cắt cụt)."""
    cleaned = strip_qwen_think(raw_text)
    if not cleaned:
        return {}
    try:
        obj = json.loads(cleaned)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass

    m = JSON_FENCE_RE.search(cleaned)
    if m:
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(cleaned[start : end + 1])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass

    return _recover_truncated_json(cleaned)


class UnifiedKaggleAIClient:
    """Gọi đồng bộ LLM (Qwen3-4B), Embedding (BGE-M3) và Reranker (BGE-Reranker-v2-m3)."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.cfg = settings or get_settings()
        self.llm_client = OpenAI(
            base_url=self.cfg.llm_base_url,
            api_key=self.cfg.llm_api_key or "ollama",
            timeout=self.cfg.llm_timeout_seconds,
        )
        self.embed_base = (self.cfg.embedder_base_url or self.cfg.llm_base_url).rstrip("/")
        self.rerank_base = (self.cfg.reranker_base_url or self.cfg.llm_base_url).rstrip("/")
        self._headers = {"Content-Type": "application/json"}
        if self.cfg.llm_api_key:
            self._headers["Authorization"] = f"Bearer {self.cfg.llm_api_key}"

    def _candidate_models(self) -> list[str]:
        raw = [self.cfg.llm_model] + [
            m.strip() for m in (self.cfg.llm_fallback_models or "").split(",") if m.strip()
        ]
        return list(dict.fromkeys(m for m in raw if m))

    def _call_single_model(
        self,
        model_name: str,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float | None,
        max_tokens: int | None,
        seed: int | None,
        disable_think: bool,
    ) -> dict[str, Any]:
        base_low = (self.cfg.llm_base_url or "").lower()
        model_low = model_name.lower()
        is_google_api = "generativelanguage.googleapis.com" in base_low or model_low.startswith(
            ("gemini", "gemma")
        )
        is_gemma = model_low.startswith("gemma")
        is_qwen3 = "qwen3" in model_low

        # Gemma 4 trên Free Tier có trần 16K TPM -> giới hạn độ dài prompt an toàn để tránh 429 TPM
        effective_user = user_prompt[:11000] if is_gemma and len(user_prompt) > 11000 else user_prompt
        u_content = f"/no_think\n{effective_user}" if (disable_think and is_qwen3) else effective_user

        eff_max_tokens = max_tokens or self.cfg.llm_max_tokens
        if is_google_api and not is_gemma:
            eff_max_tokens = max(eff_max_tokens, 2048)

        messages = (
            [{"role": "user", "content": f"{system_prompt}\n\n{u_content}"}]
            if is_gemma
            else [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": u_content},
            ]
        )

        kwargs: dict[str, Any] = {
            "model": model_name,
            "temperature": self.cfg.llm_temperature if temperature is None else temperature,
            "max_tokens": eff_max_tokens,
            "messages": messages,
        }
        if not is_gemma:
            kwargs["response_format"] = {"type": "json_object"}
        if not is_google_api:
            kwargs["seed"] = self.cfg.random_seed if seed is None else seed

        try:
            resp = self.llm_client.chat.completions.create(**kwargs)
        except Exception as first_exc:
            # Nếu lỗi 429 / quota / 503 / model không tồn tại -> ném ra ngay để chuyển model dự phòng
            err_low = str(first_exc).lower()
            if any(k in err_low for k in ("429", "rate limit", "resource_exhausted", "quota", "503", "overloaded", "not found", "404")):
                raise
            # Ngược lại thử bỏ response_format & seed cho các provider hạn chế tham số
            if "response_format" in kwargs or "seed" in kwargs:
                kwargs.pop("response_format", None)
                kwargs.pop("seed", None)
                resp = self.llm_client.chat.completions.create(**kwargs)
            else:
                raise

        raw = resp.choices[0].message.content or ""
        usage = resp.usage
        p_tok = int(usage.prompt_tokens) if usage and usage.prompt_tokens else 0
        c_tok = int(usage.completion_tokens) if usage and usage.completion_tokens else 0
        return {
            "parsed": extract_json_object(raw),
            "raw_text": strip_qwen_think(raw),
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "model_used": model_name,
        }

    def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        seed: int | None = None,
        disable_think: bool = True,
        model_override: list[str] | None = None,
    ) -> dict[str, Any]:
        """Gọi LLM OpenAI-compatible kèm Auto-Fallback khi gặp lỗi 429/quota/503."""
        candidates = (
            list(dict.fromkeys([m.strip() for m in model_override if m and m.strip()] + self._candidate_models()))
            if model_override
            else self._candidate_models()
        )
        last_exc: Exception | None = None
        for idx, model_name in enumerate(candidates):
            try:
                return self._call_single_model(
                    model_name,
                    system_prompt,
                    user_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    seed=seed,
                    disable_think=disable_think,
                )
            except Exception as exc:
                last_exc = exc
                if idx + 1 < len(candidates):
                    logger.warning(
                        "LLM model '%s' failed (%s); falling back to '%s'",
                        model_name,
                        str(exc)[:180],
                        candidates[idx + 1],
                    )
                    continue
                raise
        assert last_exc is not None
        raise last_exc

    def embed_query(self, query: str) -> list[float]:
        """Tạo vector BGE-M3 cho 1 câu truy vấn qua Kaggle Gateway `/v1/embeddings`."""
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(
                f"{self.embed_base}/embeddings",
                headers=self._headers,
                json={"model": self.cfg.embedding_model, "input": [query]},
            )
            resp.raise_for_status()
            return resp.json()["data"][0]["embedding"]

    def rerank(
        self,
        query: str,
        candidates: list[dict[str, Any]],
        top_n: int = 8,
    ) -> list[dict[str, Any]]:
        """Rerank danh sách ứng viên bằng `BAAI/bge-reranker-v2-m3` qua `/v1/rerank`."""
        if not candidates:
            return []
        docs = [
            f"{c.get('context_header', '')}\n{c.get('text', '')}".strip()[:2500]
            for c in candidates
        ]
        with httpx.Client(timeout=90.0) as client:
            resp = client.post(
                f"{self.rerank_base}/rerank",
                headers=self._headers,
                json={
                    "model": self.cfg.reranker_model,
                    "query": query,
                    "documents": docs,
                    "top_n": min(top_n, len(candidates)),
                },
            )
            resp.raise_for_status()
            ranked = resp.json()["results"]

        out: list[dict[str, Any]] = []
        for rank, item in enumerate(ranked, start=1):
            cand = dict(candidates[item["index"]])
            cand["rerank_score"] = float(item["relevance_score"])
            cand["rank"] = rank
            out.append(cand)
        return out
