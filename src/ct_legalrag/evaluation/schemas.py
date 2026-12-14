"""Chuẩn hóa đối tượng kết quả đầu ra & báo cáo đánh giá thống nhất cho M1–M5 (Phase 3 — P3.2)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

VerdictType = Literal["LEGAL", "ILLEGAL", "CONDITIONAL_NEED_INFO", "FACTUAL_EXPLANATION"]


class ConditionAssessment(BaseModel):
    condition_id: str = ""
    description: str = ""
    status: Literal["SATISFIED", "VIOLATED", "MISSING_INFO", "NOT_APPLICABLE"] = "NOT_APPLICABLE"
    citation: str | None = None


class ExceptionAssessment(BaseModel):
    exception_id: str = ""
    description: str = ""
    status: Literal[
        "TRIGGERED_VIOLATED", "TRIGGERED_WAIVED", "MISSING_INFO", "NOT_APPLICABLE"
    ] = "NOT_APPLICABLE"
    citation: str | None = None


class PredictionRecord(BaseModel):
    """Đầu ra thống nhất mà mọi hệ thống (M1, M2, M3, M4, M5) bắt buộc phải trả về."""

    id: str
    system_name: str
    predicted_verdict: VerdictType = "FACTUAL_EXPLANATION"
    retrieved_unit_ids: list[str] = Field(default_factory=list)
    cited_unit_ids: list[str] = Field(default_factory=list)
    checked_conditions: list[ConditionAssessment] = Field(default_factory=list)
    checked_exceptions: list[ExceptionAssessment] = Field(default_factory=list)
    answer_text: str = ""
    detected_event_date: str | None = None
    latency_sec: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    raw_trace: dict = Field(default_factory=dict)
