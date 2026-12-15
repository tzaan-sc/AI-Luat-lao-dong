"""Module 5: Structured Verified Answer Generation + Citation Post-Check (Phase 4 — P4.5).

Nhận `ConditionEvidenceMatrix` đã kiểm chứng từ Module 4 để tổng hợp câu trả lời pháp luật
lao động tiếng Việt có cấu trúc 5 phần rõ ràng, kèm hậu kiểm trích dẫn (`sanitize_citations`):
  - Sửa tự động lỗi gõ nhầm nhãn phiên bản (VD `v2019` -> `v2021` có thật trong bằng chứng).
  - Loại bỏ mọi `unit_id` không tồn tại trong corpus hoặc ngoài tập bằng chứng đã truy xuất
    (đưa `Hallucinated Citation Rate -> 0%`).
  - Lọc hiệu lực thời gian hậu kỳ theo `event_date` (và `comparison_date` cho Q6_compare).
"""

from __future__ import annotations

import re
from typing import Any

from ct_legalrag.evaluation.metrics import _hierarchical_match
from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient, extract_json_object, strip_qwen_think
from ct_legalrag.reasoning.query_understanding import QueryAnalysis
from ct_legalrag.reasoning.verifier import ConditionEvidenceMatrix
from ct_legalrag.retrieval.baselines import _format_evidence_block
from ct_legalrag.retrieval.ct_retriever import RetrievedEvidenceBundle

_UID_VERSION_RE = re.compile(r"^([^:]+):([^:]+):(.+)$")


def _unit_valid_on_any(unit: dict[str, Any], dates: list[str]) -> bool:
    if not dates:
        return True
    ef = unit.get("effective_from") or "0000-01-01"
    et = unit.get("effective_to")
    return any(ef <= dt and (et is None or et >= dt) for dt in dates)


def sanitize_citations(
    raw_cited_ids: list[str],
    retrieved_unit_ids: list[str],
    matrix: ConditionEvidenceMatrix | None,
    unit_map: dict[str, dict[str, Any]],
    *,
    allowed_dates: list[str],
    enable_temporal_filter: bool = True,
    enable_postcheck: bool = True,
) -> list[str]:
    """Hậu kiểm & chuẩn hóa trích dẫn pháp lý để triệt tiêu citation hallucination & sai hiệu lực."""
    merged: list[str] = list(raw_cited_ids)
    if matrix is not None:
        for c in matrix.conditions:
            if c.citation and c.status != "NOT_APPLICABLE":
                merged.append(c.citation)
        for e in matrix.exceptions:
            if e.citation and e.status != "NOT_APPLICABLE":
                merged.append(e.citation)

    if not enable_postcheck:
        return list(dict.fromkeys(c.strip() for c in merged if isinstance(c, str) and c.strip()))

    # Tạo bảng ánh xạ (doc_code, tail_article_clause) -> retrieved_uid hợp lệ để sửa lỗi gõ nhầm version_tag
    tail_to_retrieved: dict[tuple[str, str], str] = {}
    for ruid in retrieved_unit_ids:
        u = unit_map.get(ruid)
        if u is None:
            continue
        if enable_temporal_filter and not _unit_valid_on_any(u, allowed_dates):
            continue
        m = _UID_VERSION_RE.match(ruid)
        if m:
            tail_to_retrieved.setdefault((m.group(1), m.group(3)), ruid)

    cleaned: list[str] = []
    for raw in merged:
        if not isinstance(raw, str):
            continue
        cid = raw.strip()
        if not cid:
            continue

        resolved: str | None = None
        if cid in unit_map and any(_hierarchical_match(cid, r) for r in retrieved_unit_ids):
            if (not enable_temporal_filter) or _unit_valid_on_any(unit_map[cid], allowed_dates):
                resolved = cid
        else:
            # Thử sửa lỗi gõ nhầm version_tag (VD: 45-2019-QH14:v2019:Art36 -> 45-2019-QH14:v2021:Art36)
            m = _UID_VERSION_RE.match(cid)
            if m and (m.group(1), m.group(3)) in tail_to_retrieved:
                resolved = tail_to_retrieved[(m.group(1), m.group(3))]

        if resolved and resolved not in cleaned:
            cleaned.append(resolved)

    # Nếu sau hậu kiểm vẫn rỗng, lấy tối đa 3 căn cứ hợp lệ hàng đầu từ tập truy xuất
    if not cleaned:
        for ruid in retrieved_unit_ids:
            u = unit_map.get(ruid)
            if u is None:
                continue
            if enable_temporal_filter and not _unit_valid_on_any(u, allowed_dates):
                continue
            cleaned.append(ruid)
            if len(cleaned) >= 3:
                break

    return cleaned


SYSTEM_PROMPT_SYNTHESIZER = """Bạn là Trợ lý Pháp Luật Lao Động Việt Nam (Module 5 — CT-LegalRAG).
Hãy viết câu trả lời pháp lý chuẩn xác, mạch lạc bằng tiếng Việt dựa ĐÚNG trên MA TRẬN KIỂM CHỨNG ĐÃ XÁC THỰC và BẰNG CHỨNG PHÁP LUẬT dưới đây.

YÊU CẦU BẮT BUỘC:
1. PHẢI giữ nguyên kết luận pháp lý đã xác thực (`verified_verdict`):
   - `LEGAL`: Đúng pháp luật / đủ điều kiện.
   - `ILLEGAL`: Trái pháp luật / không đủ điều kiện.
   - `CONDITIONAL_NEED_INFO`: Phụ thuộc điều kiện — cần bổ sung thông tin trước khi kết luận dứt khoát.
   - `FACTUAL_EXPLANATION`: Giải thích / tra cứu / so sánh quy định pháp luật.
2. Trình bày ngắn gọn, đầy đủ 5 phần:
   (1) Kết luận pháp lý;
   (2) Mốc thời gian & văn bản pháp luật áp dụng;
   (3) Phân tích từng điều kiện bắt buộc;
   (4) Kiểm tra các trường hợp ngoại lệ & bảo vệ đặc biệt;
   (5) Thông tin cần bổ sung (nếu có) & Căn cứ pháp lý.
3. CHỈ trích dẫn các `unit_id` nằm trong danh sách bằng chứng hợp lệ.

Trả về DUY NHẤT 1 JSON hợp lệ:
{
  "cited_unit_ids": ["unit_id_1", "unit_id_2"],
  "answer_text": "Câu trả lời tiếng Việt đầy đủ 5 phần..."
}"""


def render_deterministic_answer(
    analysis: QueryAnalysis,
    matrix: ConditionEvidenceMatrix,
    cited_unit_ids: list[str],
) -> str:
    """Sinh câu trả lời 5 phần tất định từ Matrix (dùng cho test offline hoặc fallback)."""
    verdict_vi = {
        "LEGAL": "Đúng pháp luật / Đủ điều kiện theo quy định hiện hành.",
        "ILLEGAL": "Trái pháp luật / Không đáp ứng điều kiện luật định.",
        "CONDITIONAL_NEED_INFO": "Chưa đủ dữ kiện để kết luận dứt khoát — phụ thuộc các điều kiện cần làm rõ.",
        "FACTUAL_EXPLANATION": "Giải thích quy định pháp luật lao động áp dụng cho tình huống.",
    }[matrix.consistent_verdict]

    date_str = (
        f"So sánh mốc {analysis.comparison_date} và {analysis.event_date}"
        if analysis.comparison_date
        else f"Mốc hiệu lực áp dụng: {analysis.event_date}"
    )

    lines = [
        f"1. Kết luận pháp lý: {verdict_vi}",
        f"2. Mốc thời gian & văn bản áp dụng: {date_str}.",
        "3. Phân tích các điều kiện bắt buộc:",
    ]
    for c in matrix.conditions:
        if c.status == "NOT_APPLICABLE" and not c.citation:
            continue
        cit = f" [{c.citation}]" if c.citation else ""
        lines.append(f"   - {c.description} ({c.status}){cit}: {c.rationale or 'Đã đối chiếu căn cứ pháp lý.'}")

    lines.append("4. Kiểm tra ngoại lệ & trường hợp bảo vệ đặc biệt:")
    active_excs = [e for e in matrix.exceptions if e.status != "NOT_APPLICABLE" or e.citation]
    if active_excs:
        for e in active_excs:
            cit = f" [{e.citation}]" if e.citation else ""
            lines.append(f"   - {e.description} ({e.status}){cit}: {e.rationale or 'Đã rà soát.'}")
    else:
        lines.append("   - Không phát sinh ngoại lệ cản trở trực tiếp trong dữ kiện đã nêu.")

    lines.append("5. Thông tin cần bổ sung & Căn cứ pháp lý:")
    if matrix.missing_info_questions:
        lines.append("   - Cần làm rõ: " + "; ".join(matrix.missing_info_questions))
    lines.append("   - Căn cứ pháp lý: " + (", ".join(cited_unit_ids) if cited_unit_ids else "(Không có)"))
    return "\n".join(lines)


class StructuredAnswerGenerator:
    """Module 5: Tổng hợp câu trả lời có cấu trúc từ `ConditionEvidenceMatrix` + Citation Post-Check."""

    def __init__(
        self,
        llm_client: UnifiedKaggleAIClient | None = None,
        *,
        enable_temporal_filter: bool = True,
        enable_citation_postcheck: bool = True,
    ) -> None:
        self.llm_client = llm_client
        self.enable_temporal_filter = enable_temporal_filter
        self.enable_citation_postcheck = enable_citation_postcheck

    def build_synthesis_prompt(
        self,
        query: str,
        analysis: QueryAnalysis,
        matrix: ConditionEvidenceMatrix,
        bundle: RetrievedEvidenceBundle,
    ) -> str:
        matrix_summary = {
            "verified_verdict": matrix.consistent_verdict,
            "guard_reason": matrix.guard_reason,
            "conditions": [
                {
                    "condition_id": c.condition_id,
                    "description": c.description,
                    "status": c.status,
                    "citation": c.citation,
                    "rationale": c.rationale,
                }
                for c in matrix.conditions
            ],
            "exceptions": [
                {
                    "exception_id": e.exception_id,
                    "description": e.description,
                    "status": e.status,
                    "citation": e.citation,
                    "rationale": e.rationale,
                }
                for e in matrix.exceptions
                if e.status != "NOT_APPLICABLE" or e.citation
            ],
            "missing_info_questions": matrix.missing_info_questions,
        }
        import json

        return (
            f"CÂU HỎI NGƯỜI DÙNG:\n{query}\n\n"
            f"MỐC THỜI GIAN ÁP DỤNG: {analysis.event_date}"
            + (f" (so sánh với {analysis.comparison_date})" if analysis.comparison_date else "")
            + "\n\n"
            f"MA TRẬN KIỂM CHỨNG ĐÃ XÁC THỰC:\n{json.dumps(matrix_summary, ensure_ascii=False, indent=2)}\n\n"
            f"BẰNG CHỨNG PHÁP LUẬT HỢP LỆ:\n{_format_evidence_block(bundle.passages)}\n\n"
            "Hãy tổng hợp câu trả lời 5 phần và trả về JSON chuẩn:"
        )

    def generate(
        self,
        query: str,
        analysis: QueryAnalysis,
        matrix: ConditionEvidenceMatrix,
        bundle: RetrievedEvidenceBundle,
        unit_map: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        retrieved_ids = [p["unit_id"] for p in bundle.passages]
        allowed_dates = [analysis.event_date] + (
            [analysis.comparison_date] if analysis.comparison_date else []
        )

        if self.llm_client is None:
            cited = sanitize_citations(
                [],
                retrieved_ids,
                matrix,
                unit_map,
                allowed_dates=allowed_dates,
                enable_temporal_filter=self.enable_temporal_filter,
                enable_postcheck=self.enable_citation_postcheck,
            )
            return {
                "cited_unit_ids": cited,
                "answer_text": render_deterministic_answer(analysis, matrix, cited),
                "prompt_tokens": 0,
                "completion_tokens": 0,
            }

        user_prompt = self.build_synthesis_prompt(query, analysis, matrix, bundle)
        res = self.llm_client.chat_json(
            SYSTEM_PROMPT_SYNTHESIZER,
            user_prompt,
            max_tokens=1024,
            temperature=0.0,
            seed=42,
        )
        parsed = res.get("parsed") or extract_json_object(res.get("raw_text", ""))
        raw_cited = [
            str(c).strip()
            for c in (parsed.get("cited_unit_ids") or [])
            if isinstance(c, str) and c.strip()
        ]
        cited = sanitize_citations(
            raw_cited,
            retrieved_ids,
            matrix,
            unit_map,
            allowed_dates=allowed_dates,
            enable_temporal_filter=self.enable_temporal_filter,
            enable_postcheck=self.enable_citation_postcheck,
        )
        answer_text = str(parsed.get("answer_text") or "").strip()
        if not answer_text:
            clean_raw = strip_qwen_think(res.get("raw_text", ""))
            answer_text = clean_raw or render_deterministic_answer(analysis, matrix, cited)

        return {
            "cited_unit_ids": cited,
            "answer_text": answer_text,
            "prompt_tokens": int(res.get("prompt_tokens", 0)),
            "completion_tokens": int(res.get("completion_tokens", 0)),
        }
