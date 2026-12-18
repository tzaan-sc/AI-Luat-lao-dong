"""Module 4: Condition & Exception Verification + Corrective Loop — Đóng góp C3 (Phase 4 — P4.4).

Xây dựng `ConditionEvidenceMatrix` bằng cách đối chiếu có cấu trúc từng điều kiện bắt buộc
và ngoại lệ ẩn với bằng chứng pháp lý hợp lệ tại `event_date`:
  1. **Corrective Retrieval Loop (`max_corrective_iterations = 1`):** Nếu điều kiện bắt buộc hoặc
     ngoại lệ trọng yếu thiếu bằng chứng trong tập truy xuất ban đầu, tự động truy xuất bổ sung
     nhắm riêng vào điều kiện/ngoại lệ đó.
  2. **Structured Verification (`Qwen/Qwen3-4B` JSON):** Chấm trạng thái từng điều kiện
     (`SATISFIED | VIOLATED | MISSING_INFO | NOT_APPLICABLE`) và ngoại lệ
     (`TRIGGERED_VIOLATED | TRIGGERED_WAIVED | MISSING_INFO | NOT_APPLICABLE`), ép `citation`
     nằm đúng trong tập `retrieved_unit_ids`.
  3. **Deterministic Legal Consistency Guard (`derive_consistent_verdict`):**
     - `FACTUAL_LOOKUP` / `TEMPORAL_COMPARISON` -> `FACTUAL_EXPLANATION`
     - Bất kỳ ngoại lệ cấm nào (`prohibits_termination`) ở trạng thái `TRIGGERED_VIOLATED` -> `ILLEGAL`
     - Bất kỳ điều kiện bắt buộc nào ở trạng thái `VIOLATED` (chưa được miễn bởi `TRIGGERED_WAIVED`) -> `ILLEGAL`
     - Còn điều kiện bắt buộc ở trạng thái `MISSING_INFO` -> `CONDITIONAL_NEED_INFO` (chặn đoán liều!)
     - Toàn bộ điều kiện bắt buộc `SATISFIED` (hoặc miễn hợp lệ) và không vi phạm ngoại lệ -> `LEGAL`.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from ct_legalrag.evaluation.metrics import _hierarchical_match
from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient, extract_json_object
from ct_legalrag.reasoning.condition_extractor import DecompositionPlan
from ct_legalrag.reasoning.query_understanding import QueryAnalysis
from ct_legalrag.retrieval.baselines import VALID_VERDICTS, _format_evidence_block
from ct_legalrag.retrieval.ct_retriever import CTTemporalGraphRetriever, RetrievedEvidenceBundle

CondStatus = Literal["SATISFIED", "VIOLATED", "MISSING_INFO", "NOT_APPLICABLE"]
ExcStatus = Literal["TRIGGERED_VIOLATED", "TRIGGERED_WAIVED", "MISSING_INFO", "NOT_APPLICABLE"]
VerdictType = Literal["LEGAL", "ILLEGAL", "CONDITIONAL_NEED_INFO", "FACTUAL_EXPLANATION"]


class ConditionVerificationItem(BaseModel):
    condition_id: str
    description: str
    category: str = "general"
    is_mandatory: bool = True
    status: CondStatus = "NOT_APPLICABLE"
    citation: str | None = None
    rationale: str = ""
    evidence_missing: bool = False


class ExceptionVerificationItem(BaseModel):
    exception_id: str
    description: str
    effect: str = "prohibits_termination"
    status: ExcStatus = "NOT_APPLICABLE"
    citation: str | None = None
    rationale: str = ""
    evidence_missing: bool = False


class ConditionEvidenceMatrix(BaseModel):
    conditions: list[ConditionVerificationItem] = Field(default_factory=list)
    exceptions: list[ExceptionVerificationItem] = Field(default_factory=list)
    preliminary_verdict: VerdictType = "FACTUAL_EXPLANATION"
    consistent_verdict: VerdictType = "FACTUAL_EXPLANATION"
    guard_reason: str = ""
    corrective_rounds_run: int = 0
    added_unit_ids: list[str] = Field(default_factory=list)
    missing_info_questions: list[str] = Field(default_factory=list)
    prompt_tokens: int = 0
    completion_tokens: int = 0


def _ground_citation(
    raw_cid: str | None,
    retrieved_ids: list[str],
    governed_ids: list[str],
) -> str | None:
    """Đảm bảo mọi trích dẫn của điều kiện/ngoại lệ đều bám sát `retrieved_ids` (0% bịa)."""
    if raw_cid and isinstance(raw_cid, str):
        c = raw_cid.strip()
        if c in retrieved_ids:
            return c
        for r in retrieved_ids:
            if _hierarchical_match(c, r):
                return r
    for g in governed_ids:
        if g in retrieved_ids:
            return g
        for r in retrieved_ids:
            if _hierarchical_match(g, r):
                return r
    return None


def derive_consistent_verdict(
    analysis: QueryAnalysis,
    conditions: list[ConditionVerificationItem],
    exceptions: list[ExceptionVerificationItem],
    preliminary_verdict: str,
) -> tuple[VerdictType, str]:
    """Bộ kiểm tra nhất quán tất định (Consistency Guard) của Đóng góp C3."""
    prelim: VerdictType = (
        preliminary_verdict if preliminary_verdict in VALID_VERDICTS else "FACTUAL_EXPLANATION"
    )  # type: ignore[assignment]

    # Quy tắc 1: Câu hỏi tra cứu quy định chung hoặc so sánh 2 mốc thời gian -> FACTUAL_EXPLANATION
    if analysis.question_intent in {"FACTUAL_LOOKUP", "TEMPORAL_COMPARISON"}:
        return "FACTUAL_EXPLANATION", f"intent={analysis.question_intent} -> FACTUAL_EXPLANATION"

    # Quy tắc 2: Vi phạm ngoại lệ cấm chấm dứt / cấm kỷ luật (Điều 37, Điều 122.4, Điều 137.3, Điều 177.3)
    violated_prohibitions = [
        e
        for e in exceptions
        if e.status == "TRIGGERED_VIOLATED"
        and e.effect in {"prohibits_termination", "modifies_rule"}
    ]
    if violated_prohibitions:
        ids = ",".join(e.exception_id for e in violated_prohibitions)
        return "ILLEGAL", f"prohibiting_exception_violated({ids}) -> ILLEGAL"

    # Kiểm tra xem có ngoại lệ miễn báo trước (Điều 35.2, Điều 36.3, Điều 138.1) được kích hoạt không
    notice_waived = any(
        e.status == "TRIGGERED_WAIVED" and e.effect == "waives_notice" for e in exceptions
    )

    # Quy tắc 3: Bất kỳ điều kiện bắt buộc nào bị VI PHẠM (và không được miễn báo trước) -> ILLEGAL
    violated_conds = [
        c
        for c in conditions
        if c.is_mandatory
        and c.status == "VIOLATED"
        and not (notice_waived and c.category == "notice_period")
    ]
    if violated_conds:
        ids = ",".join(c.condition_id for c in violated_conds)
        return "ILLEGAL", f"mandatory_condition_violated({ids}) -> ILLEGAL"

    # Quy tắc 4 (Missing-Info Gate): Không có vi phạm chắc chắn, nhưng thiếu dữ kiện ở điều kiện bắt buộc
    # hoặc ngoại lệ nghi ngờ -> BẮT BUỘC CONDITIONAL_NEED_INFO (chặn đoán liều trên câu underspecified!)
    missing_conds = [
        c
        for c in conditions
        if c.is_mandatory
        and c.status == "MISSING_INFO"
        and not (notice_waived and c.category == "notice_period")
    ]
    missing_excs = [e for e in exceptions if e.status == "MISSING_INFO"]
    if missing_conds or missing_excs:
        ids = ",".join([c.condition_id for c in missing_conds] + [e.exception_id for e in missing_excs])
        return "CONDITIONAL_NEED_INFO", f"missing_mandatory_info({ids}) -> CONDITIONAL_NEED_INFO"

    # Quy tắc 5: Toàn bộ điều kiện bắt buộc đã áp dụng đều SATISFIED (hoặc miễn hợp lệ) -> LEGAL
    active_conds = [c for c in conditions if c.is_mandatory and c.status != "NOT_APPLICABLE"]
    if active_conds and all(
        c.status == "SATISFIED" or (notice_waived and c.category == "notice_period")
        for c in active_conds
    ):
        return "LEGAL", "all_mandatory_conditions_satisfied -> LEGAL"

    return prelim, f"fallback_preliminary({prelim})"


SYSTEM_PROMPT_VERIFIER = """Bạn là Bộ Kiểm Chứng Điều Kiện & Ngoại Lệ Pháp Luật Lao Động Việt Nam (Module 4 — CT-LegalRAG).
Nhiệm vụ: Đối chiếu NGHIÊM NGẶT các dữ kiện thực tế trong CÂU HỎI với DANH SÁCH ĐIỀU KIỆN BẮT BUỘC, NGOẠI LỆ ẨN và BẰNG CHỨNG PHÁP LUẬT đã truy xuất.

NGUYÊN TẮC BẮT BUỘC:
1. KHÔNG ĐƯỢC ĐOÁN LIỀU: Nếu tình huống chưa nêu rõ 1 dữ kiện cốt lõi quyết định đúng/sai (ví dụ: không rõ loại HĐLĐ để biết cần báo trước 45 hay 30 hay 3 ngày; không rõ công ty có lý do hợp pháp hay không; không rõ đã đủ 12 tháng đóng BHTN/nộp hồ sơ trong 3 tháng hay chưa; không rõ lý do nghỉ có thuộc trường hợp miễn báo trước hay không; không rõ có vi phạm quy trình họp kỷ luật/bảo vệ đặc biệt hay không) -> PHẢI đánh trạng thái "MISSING_INFO" cho điều kiện/ngoại lệ đó và liệt kê câu hỏi cần làm rõ vào "missing_info_questions"!
2. Chỉ sử dụng đúng `unit_id` có trong phần BẰNG CHỨNG PHÁP LUẬT ĐƯỢC TRUY XUẤT cho trường `citation`.
3. Kiểm tra kỹ ngoại lệ bảo vệ (Điều 37: ốm đau/TNLĐ, nghỉ hằng năm, mang thai/thai sản/con <12 tháng; Điều 177.3: ban lãnh đạo tổ chức đại diện NLĐ; Điều 122.4: tạm cấm kỷ luật; Điều 7 NĐ 145: ngành nghề đặc thù 120 ngày; Điều 35.2 & 36.3: miễn báo trước).
4. Với câu hỏi tra cứu/so sánh (intent = FACTUAL_LOOKUP hoặc TEMPORAL_COMPARISON), `preliminary_verdict` là "FACTUAL_EXPLANATION".

Trả về DUY NHẤT 1 JSON hợp lệ:
{
  "preliminary_verdict": "LEGAL | ILLEGAL | CONDITIONAL_NEED_INFO | FACTUAL_EXPLANATION",
  "checked_conditions": [
    {"condition_id": "...", "status": "SATISFIED|VIOLATED|MISSING_INFO|NOT_APPLICABLE", "citation": "unit_id hoặc null", "rationale": "ngắn gọn 1 câu"}
  ],
  "checked_exceptions": [
    {"exception_id": "...", "status": "TRIGGERED_VIOLATED|TRIGGERED_WAIVED|MISSING_INFO|NOT_APPLICABLE", "citation": "unit_id hoặc null", "rationale": "ngắn gọn 1 câu"}
  ],
  "missing_info_questions": ["Câu hỏi cần làm rõ (nếu có)"]
}"""


SYSTEM_PROMPT_VERIFY_AND_SYNTHESIZE = """Bạn là Hệ thống Suy Luận & Kiểm Chứng Pháp Luật Lao Động Việt Nam (CT-LegalRAG — Module 4 & 5).
Nhiệm vụ: Đối chiếu NGHIÊM NGẶT tình huống với DANH SÁCH ĐIỀU KIỆN BẮT BUỘC, NGOẠI LỆ ẨN và BẰNG CHỨNG PHÁP LUẬT đã truy xuất, sau đó tổng hợp câu trả lời chuẩn xác bằng tiếng Việt.

NGUYÊN TẮC BẮT BUỘC:
1. PHÂN BIỆT CHÍNH XÁC CHẾ ĐỊNH PHÁP LÝ: Tuyệt đối KHÔNG nhầm lẫn giữa **Đơn phương chấm dứt HĐLĐ** (Điều 35, 36, 37 BLLĐ) với **Xử lý kỷ luật sa thải** (Điều 122, 123, 125, Khoản 3 Điều 137 BLLĐ & Điều 70 NĐ 145/2020). Lưu ý: quy định thông báo họp xử lý kỷ luật trước 5 ngày làm việc nằm ở **Khoản 2 Điều 70 NĐ 145/2020/NĐ-CP**, KHÔNG nằm ở Khoản 1 Điều 122 BLLĐ.
2. GIẢI QUYẾT ĐÚNG VẤN ĐỀ PHÁP LÝ TIÊN QUYẾT (PRIMARY ISSUE FIRST): Khi tình huống có 2 tầng (VD: công ty ép làm thêm giờ + đe dọa sa thải nếu từ chối), phải kiểm chứng tầng tiên quyết trước (Điều 107, Điều 108 BLLĐ & Điều 59, 60 NĐ 145: sự đồng ý tự nguyện + giới hạn ≤ 50%/ngày, ≤ 40 giờ/tháng, ≤ 200–300 giờ/năm), rồi mới kết luận tầng hệ quả (từ chối làm thêm giờ trái quy định không phải căn cứ sa thải tại Điều 125).
3. KẾT LUẬN DỨT KHOÁT TRÊN DỮ KIỆN ĐÃ ĐỦ, KHÔNG HỎI LAN MAN:
   - Nếu hành vi đã có dấu hiệu vi phạm rõ ràng trên dữ kiện thường lệ (VD: ép làm thêm 4h/ngày suốt 1 tháng chỉ để kịp tiến độ dự án và dọa sa thải) -> kết luận `preliminary_verdict: "ILLEGAL"`, đồng thời chỉ nêu câu hỏi xác minh ngoại lệ quyết định (VD: có thuộc trường hợp đặc biệt tại Điều 108 không?), KHÔNG đánh `CONDITIONAL_NEED_INFO` rồi hỏi chuyện mang thai/nghỉ phép ngoài trọng tâm.
   - Chỉ chọn `CONDITIONAL_NEED_INFO` khi thiếu dữ kiện cốt lõi quyết định đúng/sai (VD: báo trước 15 ngày mà chưa biết loại HĐLĐ hay lý do).
4. ĐÁNH GIÁ ĐỦ MỌI ĐIỀU KIỆN & NGOẠI LỆ: Dùng đúng mã `condition_id` và `exception_id` từ danh sách đầu vào; chỉ lấy `citation` và `cited_unit_ids` từ các `UNIT_ID` có thật trong BẰNG CHỨNG PHÁP LUẬT ĐƯỢC TRUY XUẤT.
5. PHÂN BIỆT RÕ Ý ĐỊNH CÂU HỎI:
   - Nếu `Ý định câu hỏi` là `FACTUAL_LOOKUP` hoặc `TEMPORAL_COMPARISON` -> `preliminary_verdict` BẮT BUỘC là `"FACTUAL_EXPLANATION"`.
   - Nếu `Ý định câu hỏi` là `COMPLIANCE_CHECK` -> chọn `"LEGAL"`, `"ILLEGAL"`, hoặc `"CONDITIONAL_NEED_INFO"`.
6. CHẶT CHẼ NGÔN TỪ PHÁP LÝ (CHUẨN LUẬT HỌC — KHÔNG ĐỂ BỊ BẮT LỖI KHI HỎI SÂU):
   - **Không dùng từ tuyệt đối hóa** như *"ngoại lệ duy nhất"* hay *"tuyệt đối không còn trường hợp nào khác"*; luôn bám sát văn phong luật: **"Trừ các trường hợp đặc biệt quy định tại Điều ..., ..."**
   - **Phân biệt rõ giữa *đe dọa / yêu cầu / dự định* với *quyết định đã thực hiện trên thực tế***: hành vi *đe dọa sa thải* chưa tự động đồng nghĩa với một quyết định sa thải đã ban hành; phải lập luận chặt chẽ: **"Nếu NSDLĐ thực sự thực hiện việc sa thải chỉ vì lý do ... thì quyết định sa thải không có căn cứ theo Điều 125 và bị coi là trái pháp luật."**
   - **Không bỏ sót bất kỳ tình tiết định lượng / thời lượng / mốc thời gian nào trong tình huống**: mọi con số người dùng nêu (VD: *làm thêm 4 giờ/ngày trong suốt 1 tháng*, *báo trước 15 ngày*, *nuôi con 8 tháng tuổi*...) BẮT BUỘC phải được đối chiếu cụ thể với ngưỡng luật định (VD: *không quá 50% số giờ làm việc bình thường/ngày, không quá 40 giờ/tháng, không quá 200 giờ/năm hoặc tối đa 300 giờ/năm trong một số trường hợp đặc thù*).
7. CẤU TRÚC TRÌNH BÀY `answer_text` THEO CHUẨN IRAC DỄ ĐỌC:
   - Mở đầu bằng kết luận tổng quát ngắn gọn, dứt khoát.
   - Tách rõ từng ý hỏi của người dùng bằng tiêu đề đậm (`**1. ...**`, `**2. ...**`): mỗi mục mở đầu bằng **Có / Không / Phụ thuộc điều kiện**, tiếp theo là **Căn cứ pháp lý** (Điểm, Khoản, Điều, tên văn bản đầy đủ) → **Áp dụng vào tình huống** → **Tiểu kết**.
   - Luôn có mục **`**Lưu ý quan trọng**`** ở cuối để phân tích các tình tiết định lượng bổ sung trong đề bài (giới hạn giờ/thời hạn/thủ tục liên quan) và phân biệt chế định pháp lý nếu dễ nhầm lẫn. Dùng xuống dòng (`\n\n`) và gạch đầu dòng (`- `) mạch lạc.
8. PHÂN RÃ ĐỘNG (DYNAMIC DECOMPOSITION) & KẾT QUẢ TÍNH TOÁN TẤT ĐỊNH:
   - Nếu mục `DANH SÁCH ĐIỀU KIỆN BẮT BUỘC CẦN KIỂM TRA` trống (câu hỏi ngoài Ontology có sẵn), BẮT BUỘC tự sinh 2–3 mục trong `checked_conditions` (kèm `condition_id` dạng `C_DYN_1`, `description` ngắn gọn bằng tiếng Việt, `status`, `citation` lấy đúng từ bằng chứng truy xuất) để bảng Thẩm định luôn đầy đủ.
   - Nếu prompt cung cấp mục `KẾT QUẢ TÍNH TOÁN PHÁP LÝ ĐÃ KIỂM CHỨNG`, hãy ưu tiên sử dụng chính xác con số đã tính sẵn từ công cụ tất định thay vì tự nhẩm lại!

Trả về DUY NHẤT 1 JSON hợp lệ:
{
  "preliminary_verdict": "LEGAL | ILLEGAL | CONDITIONAL_NEED_INFO | FACTUAL_EXPLANATION",
  "cited_unit_ids": ["unit_id_1", "unit_id_2"],
  "checked_conditions": [
    {"condition_id": "...", "status": "SATISFIED|VIOLATED|MISSING_INFO|NOT_APPLICABLE", "citation": "unit_id hoặc null", "rationale": "1 câu ngắn"}
  ],
  "checked_exceptions": [
    {"exception_id": "...", "status": "TRIGGERED_VIOLATED|TRIGGERED_WAIVED|MISSING_INFO|NOT_APPLICABLE", "citation": "unit_id hoặc null", "rationale": "1 câu ngắn"}
  ],
  "missing_info_questions": ["Câu hỏi cần làm rõ (nếu có)"],
  "answer_text": "Câu trả lời pháp lý tiếng Việt đầy đủ, rõ ràng, bám sát bằng chứng..."
}"""


def enforce_answer_consistency(
    draft_answer: str,
    consistent_verdict: VerdictType,
    preliminary_verdict: VerdictType,
    missing_info_questions: list[str],
    cited_unit_ids: list[str],
) -> str:
    """Đảm bảo văn bản `answer_text` nhất quán 100% với kết luận của Consistency Guard (C3)."""
    text = (draft_answer or "").strip()
    verdict_banner = {
        "LEGAL": "Kết luận pháp lý (đã kiểm chứng): ĐÚNG PHÁP LUẬT / ĐỦ ĐIỀU KIỆN theo quy định áp dụng.",
        "ILLEGAL": "Kết luận pháp lý (đã kiểm chứng): TRÁI PHÁP LUẬT / KHÔNG ĐÁP ỨNG ĐIỀU KIỆN luật định.",
        "CONDITIONAL_NEED_INFO": "Kết luận pháp lý (đã kiểm chứng): CHƯA ĐỦ DỮ KIỆN ĐỂ KẾT LUẬN DỨT KHOÁT — phụ thuộc các điều kiện cần làm rõ thêm.",
        "FACTUAL_EXPLANATION": "Giải thích & đối chiếu quy định pháp luật áp dụng:",
    }[consistent_verdict]

    if not text:
        parts = [verdict_banner]
        if missing_info_questions:
            parts.append("Thông tin cần bổ sung: " + "; ".join(missing_info_questions))
        if cited_unit_ids:
            parts.append("Căn cứ pháp lý: " + ", ".join(cited_unit_ids))
        return "\n".join(parts)

    if consistent_verdict != preliminary_verdict:
        extra = ""
        if consistent_verdict == "CONDITIONAL_NEED_INFO" and missing_info_questions:
            extra = "\nThông tin cần bổ sung để kết luận chính xác: " + "; ".join(missing_info_questions)
        return f"{verdict_banner}{extra}\n\n{text}"
    return text


class ConditionVerifier:
    """Module 4 (Đóng góp C3): Kiểm chứng điều kiện & ngoại lệ + Corrective Loop + Consistency Guard."""

    def __init__(
        self,
        llm_client: UnifiedKaggleAIClient | None = None,
        *,
        enable_corrective_loop: bool = True,
        max_corrective_iterations: int = 1,
    ) -> None:
        self.llm_client = llm_client
        self.enable_corrective_loop = enable_corrective_loop
        self.max_corrective_iterations = max_corrective_iterations

    def _find_missing_evidence_targets(
        self,
        plan: DecompositionPlan,
        bundle: RetrievedEvidenceBundle,
    ) -> list[tuple[str, str, list[str]]]:
        """Xác định các điều kiện bắt buộc / ngoại lệ quan trọng chưa có bằng chứng trong `bundle`."""
        retrieved_ids = [p["unit_id"] for p in bundle.passages]
        missing: list[tuple[str, str, list[str]]] = []

        for c in plan.required_conditions:
            if not c.is_mandatory:
                continue
            has_ev = bool(bundle.evidence_by_target.get(c.condition_id)) or any(
                any(_hierarchical_match(r, g) for r in retrieved_ids) for g in c.governed_unit_ids
            )
            if not has_ev:
                missing.append((c.condition_id, f"{c.name_vi}. {c.description[:160]}", c.governed_unit_ids))

        for e in plan.potential_exceptions[:3]:
            has_ev = bool(bundle.evidence_by_target.get(e.exception_id)) or any(
                any(_hierarchical_match(r, g) for r in retrieved_ids) for g in e.governed_unit_ids
            )
            if not has_ev and e.governed_unit_ids:
                missing.append((e.exception_id, f"{e.name_vi}. {e.description[:160]}", e.governed_unit_ids))

        return missing

    def run_corrective_retrieval(
        self,
        plan: DecompositionPlan,
        bundle: RetrievedEvidenceBundle,
        analysis: QueryAnalysis,
        retriever: CTTemporalGraphRetriever | None,
    ) -> tuple[RetrievedEvidenceBundle, int, list[str]]:
        """Chạy tối đa `max_corrective_iterations` vòng truy xuất bổ sung cho điều kiện/ngoại lệ thiếu bằng chứng."""
        if not self.enable_corrective_loop or retriever is None or self.max_corrective_iterations <= 0:
            return bundle, 0, []

        rounds_run = 0
        added_uids: list[str] = []
        passages = list(bundle.passages)
        ev_by_target = {k: list(v) for k, v in bundle.evidence_by_target.items()}

        for _ in range(self.max_corrective_iterations):
            tmp_bundle = RetrievedEvidenceBundle(
                passages=passages,
                evidence_by_target=ev_by_target,
                dates_queried=bundle.dates_queried,
                retrieval_sec=bundle.retrieval_sec,
            )
            missing_targets = self._find_missing_evidence_targets(plan, tmp_bundle)
            if not missing_targets:
                break

            rounds_run += 1
            existing_ids = {p["unit_id"] for p in passages}
            round_added = 0
            for req_id, req_q, seed_uids in missing_targets[:3]:
                new_docs = retriever.retrieve_for_missing_requirement(
                    req_id,
                    req_q,
                    seed_uids,
                    target_date=analysis.event_date,
                    existing_unit_ids=existing_ids,
                    max_new=1,
                )
                for doc in new_docs:
                    uid = doc["unit_id"]
                    passages.append(doc)
                    existing_ids.add(uid)
                    added_uids.append(uid)
                    ev_by_target.setdefault(req_id, []).append(uid)
                    round_added += 1
            if round_added == 0:
                break

        for rank, p in enumerate(passages, start=1):
            p["rank"] = rank

        updated = RetrievedEvidenceBundle(
            passages=passages,
            evidence_by_target=ev_by_target,
            dates_queried=bundle.dates_queried,
            retrieval_sec=bundle.retrieval_sec,
        )
        return updated, rounds_run, added_uids

    def build_verifier_prompt(
        self,
        query: str,
        analysis: QueryAnalysis,
        plan: DecompositionPlan,
        bundle: RetrievedEvidenceBundle,
        *,
        calculations_block: str = "",
    ) -> str:
        cond_lines = [
            f"- {c.condition_id} ({'BẮT BUỘC' if c.is_mandatory else 'Tùy chọn'}): {c.name_vi} — {c.description[:180]}"
            for c in plan.required_conditions
        ] or ["- (Không có điều kiện phân rã sẵn)"]
        exc_lines = [
            f"- {e.exception_id} [hiệu ứng={e.effect}]: {e.name_vi} — {e.description[:180]}"
            for e in plan.potential_exceptions
        ] or ["- (Không có ngoại lệ gắn sẵn)"]

        facts_str = "; ".join(analysis.extracted_facts) if analysis.extracted_facts else "(Chưa có dữ kiện tường minh)"
        date_info = (
            f"{analysis.event_date} vs {analysis.comparison_date}"
            if analysis.comparison_date
            else analysis.event_date
        )
        evidence_str = _format_evidence_block(bundle.passages)
        calc_section = (
            f"\nKẾT QUẢ TÍNH TOÁN PHÁP LÝ ĐÃ KIỂM CHỨNG (TẤT ĐỊNH — ƯU TIÊN TRÍCH DẪN CHÍNH XÁC):\n{calculations_block}\n"
            if calculations_block
            else ""
        )
        return (
            f"CÂU HỎI NGƯỜI DÙNG:\n{query}\n\n"
            f"THÔNG TIN PHÂN TÍCH:\n"
            f"- Ý định câu hỏi: {analysis.question_intent}\n"
            f"- Vai trò: {analysis.actor_role}\n"
            f"- Mốc thời gian áp dụng: {date_info}\n"
            f"- Dữ kiện đã nêu: {facts_str}\n"
            f"{calc_section}\n"
            f"DANH SÁCH ĐIỀU KIỆN BẮT BUỘC CẦN KIỂM TRA:\n" + "\n".join(cond_lines) + "\n\n"
            f"DANH SÁCH NGOẠI LỆ / BẢO VỆ CẦN RÀ SOÁT:\n" + "\n".join(exc_lines) + "\n\n"
            f"BẰNG CHỨNG PHÁP LUẬT ĐƯỢC TRUY XUẤT:\n{evidence_str}\n\n"
            "Hãy đối chiếu từng điều kiện & ngoại lệ và trả về JSON chuẩn:"
        )

    def parse_llm_matrix(
        self,
        parsed: dict[str, Any],
        analysis: QueryAnalysis,
        plan: DecompositionPlan,
        bundle: RetrievedEvidenceBundle,
        *,
        corrective_rounds_run: int = 0,
        added_unit_ids: list[str] | None = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
    ) -> ConditionEvidenceMatrix:
        """Chuẩn hóa phản hồi JSON từ LLM thành `ConditionEvidenceMatrix` & chạy Consistency Guard."""
        retrieved_ids = [p["unit_id"] for p in bundle.passages]
        plan_cond_map = {c.condition_id: c for c in plan.required_conditions}
        plan_exc_map = {e.exception_id: e for e in plan.potential_exceptions}

        llm_conds = {
            str(x.get("condition_id", "")).strip(): x
            for x in (parsed.get("checked_conditions") or [])
            if isinstance(x, dict) and x.get("condition_id")
        }
        llm_excs = {
            str(x.get("exception_id", "")).strip(): x
            for x in (parsed.get("checked_exceptions") or [])
            if isinstance(x, dict) and x.get("exception_id")
        }

        cond_items: list[ConditionVerificationItem] = []
        for c in plan.required_conditions:
            raw = llm_conds.get(c.condition_id, {})
            st = raw.get("status", "NOT_APPLICABLE")
            if st not in {"SATISFIED", "VIOLATED", "MISSING_INFO", "NOT_APPLICABLE"}:
                st = "NOT_APPLICABLE"
            cit = _ground_citation(raw.get("citation"), retrieved_ids, c.governed_unit_ids)
            cond_items.append(
                ConditionVerificationItem(
                    condition_id=c.condition_id,
                    description=c.name_vi,
                    category=c.category,
                    is_mandatory=c.is_mandatory,
                    status=st,
                    citation=cit,
                    rationale=str(raw.get("rationale") or ""),
                    evidence_missing=(cit is None),
                )
            )
        # Bổ sung điều kiện mới do LLM đề xuất (nếu dùng chiến lược prompt_only)
        for cid, raw in llm_conds.items():
            if cid in plan_cond_map:
                continue
            st = raw.get("status", "NOT_APPLICABLE")
            if st not in {"SATISFIED", "VIOLATED", "MISSING_INFO", "NOT_APPLICABLE"}:
                st = "NOT_APPLICABLE"
            cit = _ground_citation(raw.get("citation"), retrieved_ids, [])
            cond_items.append(
                ConditionVerificationItem(
                    condition_id=cid,
                    description=str(raw.get("description") or cid),
                    is_mandatory=True,
                    status=st,
                    citation=cit,
                    rationale=str(raw.get("rationale") or ""),
                    evidence_missing=(cit is None),
                )
            )

        exc_items: list[ExceptionVerificationItem] = []
        for e in plan.potential_exceptions:
            raw = llm_excs.get(e.exception_id, {})
            st = raw.get("status", "NOT_APPLICABLE")
            if st not in {"TRIGGERED_VIOLATED", "TRIGGERED_WAIVED", "MISSING_INFO", "NOT_APPLICABLE"}:
                st = "NOT_APPLICABLE"
            cit = _ground_citation(raw.get("citation"), retrieved_ids, e.governed_unit_ids)
            exc_items.append(
                ExceptionVerificationItem(
                    exception_id=e.exception_id,
                    description=e.name_vi,
                    effect=e.effect,
                    status=st,
                    citation=cit,
                    rationale=str(raw.get("rationale") or ""),
                    evidence_missing=(cit is None),
                )
            )
        for eid, raw in llm_excs.items():
            if eid in plan_exc_map:
                continue
            st = raw.get("status", "NOT_APPLICABLE")
            if st not in {"TRIGGERED_VIOLATED", "TRIGGERED_WAIVED", "MISSING_INFO", "NOT_APPLICABLE"}:
                st = "NOT_APPLICABLE"
            cit = _ground_citation(raw.get("citation"), retrieved_ids, [])
            exc_items.append(
                ExceptionVerificationItem(
                    exception_id=eid,
                    description=str(raw.get("description") or eid),
                    effect="prohibits_termination",
                    status=st,
                    citation=cit,
                    rationale=str(raw.get("rationale") or ""),
                    evidence_missing=(cit is None),
                )
            )

        prelim = str(parsed.get("preliminary_verdict") or "FACTUAL_EXPLANATION")
        if prelim not in VALID_VERDICTS:
            prelim = "FACTUAL_EXPLANATION"

        consistent, guard_reason = derive_consistent_verdict(analysis, cond_items, exc_items, prelim)
        missing_qs = [
            str(q).strip()
            for q in (parsed.get("missing_info_questions") or [])
            if isinstance(q, str) and q.strip()
        ]

        return ConditionEvidenceMatrix(
            conditions=cond_items,
            exceptions=exc_items,
            preliminary_verdict=prelim,  # type: ignore[arg-type]
            consistent_verdict=consistent,
            guard_reason=guard_reason,
            corrective_rounds_run=corrective_rounds_run,
            added_unit_ids=added_unit_ids or [],
            missing_info_questions=missing_qs,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )

    def verify(
        self,
        query: str,
        analysis: QueryAnalysis,
        plan: DecompositionPlan,
        bundle: RetrievedEvidenceBundle,
        *,
        retriever: CTTemporalGraphRetriever | None = None,
    ) -> tuple[ConditionEvidenceMatrix, RetrievedEvidenceBundle]:
        updated_bundle, rounds_run, added_uids = self.run_corrective_retrieval(
            plan, bundle, analysis, retriever
        )

        if self.llm_client is None:
            # Chế độ tất định offline (cho unit tests)
            matrix = self.parse_llm_matrix(
                {"preliminary_verdict": "FACTUAL_EXPLANATION"},
                analysis,
                plan,
                updated_bundle,
                corrective_rounds_run=rounds_run,
                added_unit_ids=added_uids,
            )
            return matrix, updated_bundle

        user_prompt = self.build_verifier_prompt(query, analysis, plan, updated_bundle)
        res = self.llm_client.chat_json(
            SYSTEM_PROMPT_VERIFIER,
            user_prompt,
            max_tokens=1024,
            temperature=0.0,
            seed=42,
        )
        parsed = res.get("parsed") or extract_json_object(res.get("raw_text", ""))
        matrix = self.parse_llm_matrix(
            parsed,
            analysis,
            plan,
            updated_bundle,
            corrective_rounds_run=rounds_run,
            added_unit_ids=added_uids,
            prompt_tokens=int(res.get("prompt_tokens", 0)),
            completion_tokens=int(res.get("completion_tokens", 0)),
        )
        return matrix, updated_bundle
