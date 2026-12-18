"""Module 1: Query Understanding (Phase 4 — P4.1).

Phân tích câu hỏi pháp luật lao động tiếng Việt thành cấu trúc `QueryAnalysis` (Pydantic):
  - `actor_role`: employee | employer | both
  - `question_intent`: COMPLIANCE_CHECK | FACTUAL_LOOKUP | TEMPORAL_COMPARISON
  - `legal_events`: 1–2 sự kiện pháp lý chuẩn từ Ontology (9 `:LegalEvent` + nhóm sửa đổi 2026)
  - `event_date` & `comparison_date`: chuẩn ISO `YYYY-MM-DD`, xử lý đúng mốc cận biên
    (VD: "Ngày 28/06/2026 (trước mốc 01/07/2026)" -> `2026-06-28`) và câu hỏi so sánh 2 mốc.
  - `extracted_facts`: danh sách dữ kiện thực tế người dùng đã cung cấp.

Hỗ trợ 2 chế độ:
  - Hybrid (Rule + LLM `Qwen/Qwen3-4B` JSON refinement) khi chạy hệ thống thật.
  - Deterministic (`llm_client=None`) cho unit tests, kiểm thử nhanh & ablation offline.
"""

from __future__ import annotations

import calendar
import re
from typing import Any, Literal

from pydantic import BaseModel, Field

from ct_legalrag.generation.llm_client import UnifiedKaggleAIClient, extract_json_object

CANONICAL_LEGAL_EVENTS: tuple[str, ...] = (
    "employer_unilateral_termination",
    "employee_unilateral_termination",
    "disciplinary_dismissal",
    "restructuring_termination",
    "illegal_termination_consequences",
    "severance_allowance",
    "job_loss_allowance",
    "unemployment_benefit",
    "electronic_contract_termination",
    "overtime_work",
    "probation_contract",
    "wage_and_salary_payment",
    "annual_leave",
    "labor_discipline_other",
    "workplace_accident_disease",
    "labor_dispute_resolution",
    "administrative_sanctions",
    "minimum_wage_compliance",
    "social_insurance_benefits",
)

DEFAULT_REF_DATE = "2026-12-10"

ActorRole = Literal["employee", "employer", "both"]
QuestionIntent = Literal["COMPLIANCE_CHECK", "FACTUAL_LOOKUP", "TEMPORAL_COMPARISON"]


class QueryAnalysis(BaseModel):
    """Đầu ra có cấu trúc của Module 1 — Query Understanding."""

    actor_role: ActorRole = "both"
    question_intent: QuestionIntent = "COMPLIANCE_CHECK"
    legal_events: list[str] = Field(default_factory=list)
    event_date: str = DEFAULT_REF_DATE
    comparison_date: str | None = None
    is_date_explicit: bool = False
    extracted_facts: list[str] = Field(default_factory=list)
    mentioned_special_topics: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# 1. Trích xuất mốc thời gian nâng cao (xử lý mốc cận biên & so sánh 2 mốc)
# ---------------------------------------------------------------------------

_ISO_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")
_DMY_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(20\d{2})\b")
_MY_RE = re.compile(r"\b(?:tháng\s+)?(0?[1-9]|1[0-2])/(20\d{2})\b", re.I)
_EFF_YEAR_RE = re.compile(r"\bhiệu\s+lực(?:\s+từ)?(?:\s+năm)?\s+(20\d{2})\b", re.I)
_YEAR_RE = re.compile(r"\b(?:năm\s+)(20\d{2})\b", re.I)

_COMPARE_CUES = (
    "so sánh",
    "khác nhau",
    "khác gì",
    "thay đổi như thế nào",
    "thay đổi gì",
    "điểm mới",
    "trước và sau khi sửa",
    "trước và sau ngày",
    "trước và sau mốc",
    "so với quy định cũ",
    "so với luật cũ",
    "so với năm",
    "so với trước",
    "giữa năm",
    "giữa tháng",
    "luật cũ",
    "quy định cũ",
    "trước ngày 01/01/2026 và từ",
    "trước ngày 01/07/2026 và từ",
)

_BOUNDARY_PREFIX_RE = re.compile(
    r"(?:trước\s+mốc|sau\s+mốc|trước\s+ngày|kể\s+từ\s+mốc|mốc\s+hiệu\s+lực|từ\s+mốc|hiệu\s+lực\s+từ)\s*$",
    re.I,
)


def _valid_date(y: int, m: int, d: int) -> str | None:
    if not (2010 <= y <= 2035 and 1 <= m <= 12):
        return None
    max_d = calendar.monthrange(y, m)[1]
    if not (1 <= d <= max_d):
        return None
    return f"{y:04d}-{m:02d}-{d:02d}"


def _has_comparison_cue(q_low: str) -> bool:
    if any(cue in q_low for cue in _COMPARE_CUES):
        return True
    # Hai văn bản kế thừa cùng xuất hiện trong 1 câu hỏi
    if ("38/2013" in q_low or "luật việc làm 2013" in q_low) and (
        "74/2025" in q_low or "luật việc làm 2025" in q_low
    ):
        return True
    if ("10/2012" in q_low or "bllđ 2012" in q_low or "bộ luật lao động 2012" in q_low) and (
        "45/2019" in q_low or "bllđ 2019" in q_low or "bộ luật lao động 2019" in q_low
    ):
        return True
    if ("trước 01/01/2026" in q_low or "năm 2025" in q_low) and (
        "từ 01/01/2026" in q_low or "năm 2026" in q_low
    ) and ("khác" in q_low or "so" in q_low or "đổi" in q_low or "và" in q_low):
        return True
    return False


def extract_temporal_dates(
    query: str,
    default_date: str = DEFAULT_REF_DATE,
) -> tuple[str, str | None, bool]:
    """Trích xuất `(event_date, comparison_date, is_date_explicit)` chính xác cho câu hỏi tiếng Việt.

    Xử lý chuẩn:
      - Phân biệt ngày sự kiện thực tế với mốc ranh giới hiệu lực (VD: `Ngày 28/06/2026 (trước mốc 01/07/2026)`
        -> giữ `2026-06-28`, KHÔNG bị đè thành `2026-07-01`).
      - Câu hỏi so sánh (`Q6_compare`) -> trích xuất đủ 2 mốc `(event_date_mới, comparison_date_cũ)`.
      - Suy luận mốc mặc định khi nhắc văn bản lịch sử (`BLLĐ 2012` -> `2019-06-01`, `Luật 38/2013` -> `2025-06-01`).
    """
    q_low = query.lower()
    is_compare = _has_comparison_cue(q_low)

    # Thu thập tất cả ứng viên ngày kèm vị trí & cờ ranh giới
    candidates: list[dict[str, Any]] = []
    used_spans: list[tuple[int, int]] = []

    def _overlaps(s: int, e: int) -> bool:
        return any(not (e <= us or s >= ue) for us, ue in used_spans)

    def _is_boundary(start_pos: int) -> bool:
        prefix = q_low[max(0, start_pos - 28) : start_pos]
        return bool(_BOUNDARY_PREFIX_RE.search(prefix))

    for m in _ISO_RE.finditer(query):
        dt = _valid_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if dt:
            used_spans.append(m.span())
            candidates.append(
                {"date": dt, "pos": m.start(), "precision": 3, "boundary": _is_boundary(m.start())}
            )

    for m in _DMY_RE.finditer(query):
        if _overlaps(*m.span()):
            continue
        dt = _valid_date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        if dt:
            used_spans.append(m.span())
            candidates.append(
                {"date": dt, "pos": m.start(), "precision": 3, "boundary": _is_boundary(m.start())}
            )

    for m in _MY_RE.finditer(query):
        if _overlaps(*m.span()):
            continue
        dt = _valid_date(int(m.group(2)), int(m.group(1)), 15)
        if dt:
            used_spans.append(m.span())
            candidates.append(
                {"date": dt, "pos": m.start(), "precision": 2, "boundary": _is_boundary(m.start())}
            )

    for m in _EFF_YEAR_RE.finditer(query):
        if _overlaps(*m.span()):
            continue
        dt = _valid_date(int(m.group(1)), 6, 15)
        if dt:
            used_spans.append(m.span())
            candidates.append(
                {"date": dt, "pos": m.start(), "precision": 2, "boundary": False}
            )

    for m in _YEAR_RE.finditer(query):
        if _overlaps(*m.span()):
            continue
        yr = int(m.group(1))
        # Bỏ qua năm ban hành nằm trong tên văn bản (VD: "Nghị định về hợp đồng lao động điện tử năm 2025")
        before = q_low[max(0, m.start() - 60) : m.start()]
        if any(w in before for w in ("bộ luật", "nghị định", "luật việc làm", "luật dân số", "sửa đổi")):
            continue
        dt = _valid_date(yr, 6, 15)
        if dt:
            used_spans.append(m.span())
            candidates.append(
                {"date": dt, "pos": m.start(), "precision": 1, "boundary": _is_boundary(m.start())}
            )

    # Suy luận mốc so sánh nếu câu hỏi so sánh nhưng chỉ ghi tên luật (không ghi ngày cụ thể)
    inferred_dates: list[str] = []
    if is_compare:
        if "38/2013" in q_low or "luật việc làm 2013" in q_low:
            inferred_dates.append("2025-10-15")
        if "74/2025" in q_low or "luật việc làm 2025" in q_low:
            inferred_dates.append("2026-05-01")
        if "10/2012" in q_low or "bllđ 2012" in q_low or "bộ luật lao động 2012" in q_low:
            inferred_dates.append("2019-06-15")
        if "45/2019" in q_low or "bllđ 2019" in q_low or "bộ luật lao động 2019" in q_low:
            inferred_dates.append("2026-05-01")
        if "337/2025" in q_low or "hợp đồng lao động điện tử" in q_low:
            if not any(c["date"].startswith("2025") for c in candidates):
                inferred_dates.append("2025-09-15")
            if not any(c["date"].startswith("2026") for c in candidates):
                inferred_dates.append("2026-08-10")
        if "124/2025" in q_low or "điều 61" in q_low or "điều 59" in q_low or "điều 154" in q_low:
            inferred_dates.extend(["2025-09-15", "2026-03-15"])
        if "113/2025" in q_low or "điều 139" in q_low or "con thứ hai" in q_low:
            inferred_dates.extend(["2026-05-15", "2026-08-15"])
        if "74/2024" in q_low or "293/2025" in q_low or "lương tối thiểu" in q_low:
            inferred_dates.extend(["2025-10-15", "2026-05-01"])

    if is_compare:
        all_dts = sorted({c["date"] for c in candidates} | set(inferred_dates))
        if len(all_dts) >= 2:
            # Mốc mới nhất làm event_date, mốc cũ nhất làm comparison_date
            return all_dts[-1], all_dts[0], bool(candidates)
        if len(all_dts) == 1:
            dt0 = all_dts[0]
            if dt0 >= "2026-01-01":
                return dt0, "2025-09-15", bool(candidates)
            return default_date, dt0, bool(candidates)
        return default_date, "2025-09-15", False

    # Không phải câu so sánh: ưu tiên ngày sự kiện thực tế (không phải mốc ranh giới)
    if not candidates:
        # Nếu chỉ nhắc tên luật cũ đơn lẻ không ghi ngày
        if "10/2012" in q_low or "bllđ 2012" in q_low or "bộ luật lao động 2012" in q_low:
            return "2020-06-15", None, True
        if "38/2013" in q_low or "luật việc làm 2013" in q_low:
            return "2025-06-15", None, True
        return default_date, None, False

    non_boundary = [c for c in candidates if not c["boundary"]]
    pool = non_boundary if non_boundary else candidates
    # Ưu tiên độ chính xác ngày đầy đủ (DD/MM/YYYY) nếu có; trong cùng độ chính xác lấy ngày xảy ra sự kiện muộn hơn
    max_prec = max(c["precision"] for c in pool)
    best_pool = [c for c in pool if c["precision"] == max_prec]
    chosen = max(best_pool, key=lambda c: c["date"])
    return chosen["date"], None, True


# ---------------------------------------------------------------------------
# 2. Nhận diện ý định câu hỏi, vai trò chủ thể, sự kiện pháp lý & dữ kiện
# ---------------------------------------------------------------------------

_COMPLIANCE_CUES = (
    "đúng hay sai",
    "đúng pháp luật không",
    "đúng luật không",
    "hợp pháp không",
    "có hợp pháp",
    "trái pháp luật không",
    "có trái pháp luật",
    "có vi phạm",
    "có quyền sa thải",
    "có quyền ép",
    "có được ép",
    "có quyền buộc",
    "có quyền bắt",
    "có được sa thải",
    "có được đơn phương chấm dứt",
    "có quyền đơn phương",
    "có được phép chấm dứt",
    "có được phép cho",
    "có được cho thôi việc",
    "có được nghỉ việc ngay",
    "có được nghỉ ngay",
    "có được hưởng trợ cấp",
    "có đủ điều kiện hưởng",
    "có phải bồi thường",
    "có hợp lệ không",
    "bị vô hiệu không",
    "có vô hiệu không",
    "có giá trị pháp lý không",
    "làm như vậy có đúng",
    "quyết định này có đúng",
    "hành vi trên có",
    "có được nghỉ 07 tháng",
    "có được nghỉ 7 tháng",
    "yêu cầu ... có đúng",
    "có đúng quy định không",
)

_FACTUAL_LOOKUP_CUES = (
    "là bao nhiêu",
    "gồm những",
    "những trường hợp nào",
    "trong trường hợp nào",
    "những nghĩa vụ nào",
    "nghĩa vụ tài chính nào",
    "bắt đầu có hiệu lực",
    "thời điểm nào",
    "cách tính",
    "tính như thế nào",
    "bao nhiêu ngày",
    "bao nhiêu tháng",
    "cần cập nhật",
    "cần lưu ý",
    "có thể rút lại",
    "có được cộng vào",
    "được cộng vào",
    "thời hạn bao lâu",
    "trình tự",
    "thủ tục như thế nào",
    "mức hưởng",
    "mức trợ cấp",
    "những quyền lợi nào",
    "quy định như thế nào",
    "áp dụng quy định nào",
    "được hưởng những gì",
)


def classify_question_intent(query: str, comparison_date: str | None) -> QuestionIntent:
    """Phân loại ý định câu hỏi để tránh lỗi M1–M4 gán nhầm `FACTUAL_EXPLANATION -> LEGAL`."""
    q_low = query.lower()
    if comparison_date is not None or _has_comparison_cue(q_low):
        return "TEMPORAL_COMPARISON"

    has_compliance = any(c in q_low for c in _COMPLIANCE_CUES) or bool(
        re.search(
            r"(?:có\s+đúng|có\s+sai|có\s+hợp\s+pháp|có\s+hợp\s+lệ|có\s+trái\s+luật|"
            r"đúng\s+hay\s+trái|đúng\s+quy\s+định\s+không|có\s+đủ\s+điều\s+kiện)",
            q_low,
        )
    )
    has_factual = any(c in q_low for c in _FACTUAL_LOOKUP_CUES)

    # Nếu hỏi cụ thể tình huống có nhân vật/công ty và hỏi đúng/sai/đủ điều kiện -> COMPLIANCE_CHECK
    has_concrete_actor = bool(
        re.search(
            r"\b(anh|chị|cô|ông|bà|tôi|nhân viên|công ty a|công ty b|doanh nghiệp phát hiện|"
            r"doanh nghiệp mở|công ty đã|công ty gửi|công ty ra quyết định|công ty sử dụng)\b",
            q_low,
        )
    )

    if has_compliance and not (has_factual and not has_concrete_actor):
        return "COMPLIANCE_CHECK"
    if has_factual:
        return "FACTUAL_LOOKUP"
    if has_concrete_actor and ("không?" in q_low or "hay không" in q_low):
        return "COMPLIANCE_CHECK"
    return "FACTUAL_LOOKUP"


def detect_actor_role(query: str) -> ActorRole:
    q_low = query.lower()
    ee_hits = sum(
        1
        for k in (
            "tôi ",
            "người lao động",
            "nlđ",
            "xin nghỉ việc",
            "trợ cấp thất nghiệp",
            "nghỉ thai sản",
            "chị ",
            "anh ",
        )
        if k in q_low
    )
    er_hits = sum(
        1
        for k in (
            "doanh nghiệp",
            "công ty",
            "người sử dụng lao động",
            "nsdlđ",
            "phòng nhân sự",
            "sa thải",
            "cắt giảm nhân sự",
        )
        if k in q_low
    )
    if er_hits > 0 and ee_hits == 0:
        return "employer"
    if ee_hits > 0 and er_hits == 0:
        return "employee"
    if any(k in q_low for k in ("doanh nghiệp có được", "công ty có quyền", "công ty ra quyết định", "phòng nhân sự")):
        return "employer"
    if any(k in q_low for k in ("tôi gửi đơn", "tôi nghỉ việc", "tôi vừa chấm dứt", "trợ cấp thất nghiệp")):
        return "employee"
    return "both"


def detect_legal_events(query: str) -> tuple[list[str], list[str]]:
    """Ánh xạ câu hỏi vào 1–2 sự kiện chuẩn trong Ontology và các chủ đề sửa đổi 2026."""
    q_low = query.lower()
    scores: dict[str, int] = {ev: 0 for ev in CANONICAL_LEGAL_EVENTS}
    special_topics: list[str] = []

    # 1. Hợp đồng lao động điện tử (NĐ 337/2025)
    if any(k in q_low for k in ("điện tử", "337/2025", "econtract", "chữ ký số", "thông điệp dữ liệu", "mã id", "gắn id")):
        scores["electronic_contract_termination"] += 5

    # 2. Bảo hiểm thất nghiệp / trợ cấp thất nghiệp (Luật 38/2013 & 74/2025)
    if any(k in q_low for k in ("thất nghiệp", "bhtn", "74/2025", "38/2013", "trung tâm dịch vụ việc làm")):
        scores["unemployment_benefit"] += 5

    # 3. Kỷ luật sa thải (Điều 122, 123, 125, NĐ 145 Điều 70)
    if any(k in q_low for k in ("sa thải", "kỷ luật", "điều 125", "điều 122", "điều 123", "tiết lộ bí mật", "trộm cắp", "tái phạm", "khiển trách")):
        scores["disciplinary_dismissal"] += 5

    # 4. Cơ cấu / công nghệ / kinh tế / sáp nhập (Điều 42, 43, 44)
    if any(k in q_low for k in ("cơ cấu", "công nghệ", "lý do kinh tế", "sáp nhập", "hợp nhất", "chia tách", "phương án sử dụng lao động", "dư thừa", "cắt giảm nhân sự", "điều 42", "điều 43")):
        scores["restructuring_termination"] += 5

    # 5. Trợ cấp mất việc làm (Điều 47)
    if any(k in q_low for k in ("trợ cấp mất việc", "mất việc làm", "điều 47")):
        scores["job_loss_allowance"] += 5
        scores["restructuring_termination"] += 2

    # 6. Trợ cấp thôi việc (Điều 46, NĐ 145 Điều 8)
    if any(k in q_low for k in ("trợ cấp thôi việc", "điều 46", "thời gian thử việc")):
        scores["severance_allowance"] += 5

    # 7. Hậu quả chấm dứt trái pháp luật (Điều 39, 40, 41)
    if any(k in q_low for k in ("trái pháp luật", "bồi thường", "nghĩa vụ tài chính", "nhận trở lại làm việc", "điều 39", "điều 40", "điều 41")):
        scores["illegal_termination_consequences"] += 4

    # 8. NLĐ đơn phương chấm dứt (Điều 35, Điều 138)
    if any(
        k in q_low
        for k in (
            "xin nghỉ việc",
            "rút lại đơn",
            "tôi gửi đơn",
            "tôi nghỉ việc",
            "nghỉ việc ngay",
            "không báo trước",
            "nợ lương",
            "không trả lương",
            "ngược đãi",
            "quấy rối",
            "điều 35",
            "người lao động đơn phương",
            "nlđ đơn phương",
            "điều chuyển",
        )
    ):
        scores["employee_unilateral_termination"] += 4

    # 9. NSDLĐ đơn phương chấm dứt (Điều 36, Điều 37, Điều 48)
    if any(
        k in q_low
        for k in (
            "công ty đơn phương",
            "doanh nghiệp đơn phương",
            "nsdlđ đơn phương",
            "cho tôi nghỉ việc",
            "cho thôi việc",
            "không hoàn thành công việc",
            "kpi",
            "bằng đại học giả",
            "kê khai sai",
            "thông tin không trung thực",
            "hỏa hoạn",
            "thiên tai",
            "tai nạn lao động",
            "ốm phải điều trị",
            "hết thời hạn tạm hoãn",
            "tự ý bỏ việc",
            "điều 36",
            "điều 37",
            "điều 48",
            "thanh toán",
            "chốt sổ",
            "bảo hiểm xã hội",
            "thuyền viên",
            "phi công",
            "ban lãnh đạo",
            "công đoàn",
        )
    ):
        scores["employer_unilateral_termination"] += 4

    # 10. Làm thêm giờ / tăng ca (Điều 107, 108 BLLĐ 2019; Điều 59, 60 NĐ 145/2020)
    if any(
        k in q_low
        for k in (
            "làm thêm giờ",
            "làm thêm ",
            "tăng ca",
            "overtime",
            "giờ làm thêm",
            "ép làm thêm",
            "ép buộc.*làm thêm",
            "từ chối làm thêm",
            "điều 107",
            "điều 108",
            "điều 60 nghị định 145",
            "điều 59 nghị định 145",
        )
    ) or bool(re.search(r"làm\s+thêm\s+\d+\s*(?:giờ|tiếng)", q_low)):
        scores["overtime_work"] += 6

    # 11. Thử việc (Điều 24–27 BLLĐ 2019) — tránh kích nhầm câu hỏi trợ cấp thôi việc nhắc thời gian thử việc
    if (
        any(k in q_low for k in ("hợp đồng thử việc", "thời gian thử việc", "lương thử việc", "hủy bỏ thử việc", "điều 24", "điều 25", "điều 26", "điều 27", "thử việc"))
        and "trợ cấp thôi việc" not in q_low
        and "điều 46" not in q_low
    ):
        scores["probation_contract"] += 5

    # 12. Tiền lương & kỳ hạn trả lương (Điều 90, 94, 95, 97, 98 BLLĐ 2019)
    if (
        any(k in q_low for k in ("trả lương", "chậm trả lương", "chậm lương", "kỳ hạn trả lương", "bảng kê trả lương", "lương tối thiểu", "điều 90", "điều 94", "điều 95", "điều 97", "điều 98"))
        and "nghỉ ngay" not in q_low
        and "không cần báo trước" not in q_low
    ):
        scores["wage_and_salary_payment"] += 4

    # 13. Nghỉ hằng năm / phép năm (Điều 113 BLLĐ 2019)
    if (
        any(k in q_low for k in ("nghỉ hằng năm", "nghỉ phép năm", "ngày phép năm", "chưa nghỉ hết phép", "thanh toán ngày phép", "điều 113"))
        and "đơn phương chấm dứt" not in q_low
        and "đang nghỉ hằng năm" not in q_low
    ):
        scores["annual_leave"] += 5

    # 14. Kỷ luật lao động khác & cấm phạt tiền / cắt lương (Điều 124, 127 BLLĐ)
    if any(
        k in q_low
        for k in (
            "phạt tiền",
            "trừ lương",
            "cắt lương",
            "khiển trách",
            "kéo dài thời hạn nâng lương",
            "cách chức",
            "điều 124",
            "điều 127",
        )
    ):
        scores["labor_discipline_other"] += 6

    # 15. Tai nạn lao động, bệnh nghề nghiệp (Luật ATVSLĐ 84/2015/QH13)
    if (
        any(k in q_low for k in ("tai nạn lao động", "bệnh nghề nghiệp", "suy giảm khả năng lao động", "84/2015", "an toàn lao động", "vệ sinh lao động"))
        and "đơn phương chấm dứt" not in q_low
    ):
        scores["workplace_accident_disease"] += 6

    # 16. Tranh chấp lao động, hòa giải bắt buộc & thời hiệu khởi kiện (Điều 187–190 BLLĐ)
    if any(
        k in q_low
        for k in (
            "thời hiệu khởi kiện",
            "khởi kiện",
            "hòa giải viên",
            "hòa giải lao động",
            "tranh chấp lao động",
            "hội đồng trọng tài",
            "điều 187",
            "điều 188",
            "điều 189",
            "điều 190",
        )
    ):
        scores["labor_dispute_resolution"] += 6

    # 17. Xử phạt vi phạm hành chính lĩnh vực lao động, BHXH (Nghị định 12/2022/NĐ-CP)
    if any(
        k in q_low
        for k in (
            "xử phạt vi phạm hành chính",
            "xử phạt hành chính",
            "bị phạt bao nhiêu",
            "mức phạt",
            "12/2022",
            "thanh tra lao động xử phạt",
        )
    ):
        scores["administrative_sanctions"] += 6

    # 18. Mức lương tối thiểu vùng (NĐ 74/2024 vs NĐ 293/2025 từ 01/01/2026)
    if any(
        k in q_low
        for k in (
            "lương tối thiểu vùng",
            "lương tối thiểu tháng",
            "lương tối thiểu giờ",
            "mức lương tối thiểu",
            "74/2024",
            "293/2025",
            "vùng i",
            "vùng ii",
            "vùng iii",
            "vùng iv",
        )
    ):
        scores["minimum_wage_compliance"] += 6

    # 19. Bảo hiểm xã hội bắt buộc, chậm/trốn đóng, lương hưu 15 năm & BHXH 1 lần (Luật BHXH 41/2024)
    if any(
        k in q_low
        for k in (
            "bhxh một lần",
            "bhxh 1 lần",
            "bảo hiểm xã hội một lần",
            "trốn đóng bhxh",
            "chậm đóng bhxh",
            "trốn đóng bảo hiểm",
            "chậm đóng bảo hiểm",
            "41/2024",
            "luật bảo hiểm xã hội 2024",
            "158/2025",
            "chế độ ốm đau",
            "15 năm đóng bảo hiểm",
            "hưởng lương hưu",
        )
    ) and "trợ cấp thất nghiệp" not in q_low and "bhtn" not in q_low:
        scores["social_insurance_benefits"] += 6

    # Các chủ đề sửa đổi 2026 đặc thù (BLLĐ hợp nhất 18/VBHN-VPQH)
    if any(k in q_low for k in ("thai sản", "sinh con", "con thứ hai", "sinh đôi", "điều 139", "113/2025", "mang thai", "nuôi con dưới 12 tháng")):
        special_topics.append("maternity_art139")
        if scores["employer_unilateral_termination"] == 0 and scores["employee_unilateral_termination"] == 0:
            scores["employer_unilateral_termination"] += 2
    if any(k in q_low for k in ("học nghề", "tập nghề", "điều 59", "điều 61", "124/2025", "trung học nghề")):
        special_topics.append("vocational_art59_61")
    if any(k in q_low for k in ("lao động nước ngoài", "giấy phép lao động", "điều 154", "71/2025", "công nghệ số")):
        special_topics.append("foreign_worker_art154")
    if any(k in q_low for k in ("thuyền viên", "tổ lái", "tàu bay", "người quản lý doanh nghiệp", "điều 7 nghị định 145")):
        special_topics.append("special_occupation_art7_nd145")
    if any(k in q_low for k in ("ban lãnh đạo", "công đoàn", "tổ chức đại diện", "điều 177")):
        special_topics.append("union_leader_art177")

    ranked = sorted(
        [(ev, sc) for ev, sc in scores.items() if sc > 0],
        key=lambda x: x[1],
        reverse=True,
    )
    if not ranked:
        if any(k in q_low for k in ("chấm dứt", "nghỉ việc", "thôi việc", "báo trước", "hợp đồng lao động")):
            return ["employer_unilateral_termination"], special_topics
        return [], special_topics
    # Giữ tối đa 2 sự kiện nổi bật nhất (hỗ trợ câu hỏi đa chặng Q4_multihop)
    top_ev = [ranked[0][0]]
    if len(ranked) > 1 and ranked[1][1] >= max(3, ranked[0][1] - 2):
        top_ev.append(ranked[1][0])
    return top_ev, special_topics


def extract_atomic_facts(query: str) -> list[str]:
    """Trích xuất nhanh các dữ kiện thực tế tường minh (số ngày báo trước, loại HĐ, tình trạng bảo vệ)."""
    facts: list[str] = []
    q_low = query.lower()

    for m in re.finditer(r"hợp đồng(?: lao động)?\s+(?:không xác định thời hạn|xác định thời hạn[^,.;]*|thời hạn\s+\d+\s+tháng|\d+\s+tháng|ngắn hạn[^,.;]*|điện tử)", q_low):
        facts.append(m.group(0).strip())
    for m in re.finditer(r"báo trước\s+(?:đúng\s+|ít nhất\s+)?\d+\s+ngày(?:\s+làm việc)?|không báo trước|nghỉ(?: việc)? ngay", q_low):
        facts.append(m.group(0).strip())
    for pat, label in (
        (r"mang thai|đang có thai", "NLĐ nữ đang mang thai"),
        (r"nghỉ thai sản|sinh con thứ hai|sinh con đầu lòng|sinh đôi", "Tình huống nghỉ thai sản / sinh con"),
        (r"nuôi con dưới 12 tháng", "NLĐ đang nuôi con dưới 12 tháng tuổi"),
        (r"tai nạn lao động|đang nằm viện|đang điều trị|ốm phải điều trị", "NLĐ đang ốm đau / tai nạn lao động điều trị"),
        (r"đang nghỉ hằng năm|nghỉ phép năm|nghỉ việc riêng", "NLĐ đang nghỉ hằng năm / nghỉ được đồng ý"),
        (r"ban lãnh đạo|tổ chức đại diện|cán bộ công đoàn", "NLĐ thuộc ban lãnh đạo tổ chức đại diện NLĐ"),
        (r"thuyền viên|tổ lái tàu bay|người quản lý doanh nghiệp", "Ngành nghề/công việc đặc thù theo Điều 7 NĐ 145/2020"),
        (r"nợ lương|không trả lương|trả lương không đúng hạn", "NSDLĐ vi phạm nghĩa vụ trả lương đúng hạn"),
        (r"tự ý bỏ việc|nghỉ không phép", "NLĐ tự ý bỏ việc"),
        (r"bằng (?:đại học )?giả|kê khai sai|thông tin không trung thực", "Cung cấp thông tin không trung thực khi giao kết HĐ"),
        (r"làm thêm\s+\d+\s*(?:giờ|tiếng)", "Yêu cầu làm thêm giờ kéo dài"),
        (r"không đồng ý làm thêm|từ chối làm thêm|không đồng ý.*làm thêm", "NLĐ không đồng ý / từ chối làm thêm giờ"),
        (r"đe dọa sa thải|dọa sa thải|sa thải.*từ chối làm thêm", "NSDLĐ đe dọa sa thải vì từ chối làm thêm giờ"),
    ):
        if re.search(pat, q_low):
            facts.append(label)

    return list(dict.fromkeys(facts))


SYSTEM_PROMPT_QUERY_UNDERSTANDING = """Bạn là chuyên gia phân tích câu hỏi pháp luật lao động Việt Nam (Module 1: Query Understanding).
Từ câu hỏi của người dùng, hãy tinh chỉnh và trả về DUY NHẤT 1 JSON hợp lệ gồm các khóa:
- "actor_role": "employee" | "employer" | "both"
- "question_intent":
  * "COMPLIANCE_CHECK": tình huống cụ thể hỏi hành vi của công ty/NLĐ đúng hay trái luật, hoặc 1 cá nhân cụ thể có đủ điều kiện hưởng quyền lợi không.
  * "FACTUAL_LOOKUP": câu hỏi tra cứu chung (mức trợ cấp bao nhiêu, trường hợp nào, thủ tục gì, nghĩa vụ nào, thời điểm hiệu lực).
  * "TEMPORAL_COMPARISON": câu hỏi so sánh quy định giữa 2 mốc thời gian hoặc 2 phiên bản luật cũ và mới.
- "legal_events": mảng 0-2 mã sự kiện hợp lệ trong danh sách:
  ["employer_unilateral_termination", "employee_unilateral_termination", "disciplinary_dismissal", "restructuring_termination", "illegal_termination_consequences", "severance_allowance", "job_loss_allowance", "unemployment_benefit", "electronic_contract_termination", "overtime_work", "probation_contract", "wage_and_salary_payment", "annual_leave", "labor_discipline_other", "workplace_accident_disease", "labor_dispute_resolution", "administrative_sanctions", "minimum_wage_compliance", "social_insurance_benefits"]
- "event_date": ngày xảy ra sự việc định dạng "YYYY-MM-DD" (chú ý: nếu câu nói "Ngày 28/06/2026 (trước mốc 01/07/2026)" thì event_date là "2026-06-28", KHÔNG lấy mốc tham chiếu!).
- "comparison_date": "YYYY-MM-DD" nếu là câu hỏi so sánh 2 mốc thời gian, ngược lại null.
- "extracted_facts": mảng các dữ kiện thực tế người dùng đã nêu trong câu hỏi (ngắn gọn, tối đa 8 mục).
KHÔNG viết giải thích ngoài JSON."""


class QueryUnderstandingModule:
    """Module 1: Kết hợp bộ trích xuất tất định tiếng Việt + tinh chỉnh tùy chọn bằng Qwen3-4B."""

    def __init__(
        self,
        llm_client: UnifiedKaggleAIClient | None = None,
        *,
        default_ref_date: str = DEFAULT_REF_DATE,
        use_llm: bool = True,
    ) -> None:
        self.llm_client = llm_client
        self.default_ref_date = default_ref_date
        self.use_llm = use_llm and (llm_client is not None)

    def analyze(self, query: str) -> QueryAnalysis:
        ev_date, cmp_date, is_explicit = extract_temporal_dates(query, self.default_ref_date)
        intent = classify_question_intent(query, cmp_date)
        actor = detect_actor_role(query)
        events, special_topics = detect_legal_events(query)
        facts = extract_atomic_facts(query)

        base = QueryAnalysis(
            actor_role=actor,
            question_intent=intent,
            legal_events=events,
            event_date=ev_date,
            comparison_date=cmp_date,
            is_date_explicit=is_explicit,
            extracted_facts=facts,
            mentioned_special_topics=special_topics,
        )

        if not self.use_llm or self.llm_client is None:
            return base

        user_prompt = (
            f"CÂU HỎI:\n{query}\n\n"
            f"PHÂN TÍCH SƠ BỘ (tham khảo, chỉnh sửa nếu cần):\n{base.model_dump_json(ensure_ascii=False)}\n\n"
            "Trả về JSON chuẩn:"
        )
        res = self.llm_client.chat_json(
            SYSTEM_PROMPT_QUERY_UNDERSTANDING,
            user_prompt,
            max_tokens=512,
            temperature=0.0,
            seed=42,
        )
        parsed = res.get("parsed") or extract_json_object(res.get("raw_text", ""))
        return self._merge_llm_output(base, parsed)

    @staticmethod
    def _merge_llm_output(base: QueryAnalysis, parsed: dict[str, Any]) -> QueryAnalysis:
        if not isinstance(parsed, dict) or not parsed:
            return base

        actor = parsed.get("actor_role")
        if actor not in {"employee", "employer", "both"}:
            actor = base.actor_role

        intent = parsed.get("question_intent")
        if intent not in {"COMPLIANCE_CHECK", "FACTUAL_LOOKUP", "TEMPORAL_COMPARISON"}:
            intent = base.question_intent
        # Giữ chắc chắn TEMPORAL_COMPARISON nếu đã phát hiện 2 mốc so sánh rõ ràng
        if base.comparison_date is not None:
            intent = "TEMPORAL_COMPARISON"

        llm_events = [
            ev for ev in (parsed.get("legal_events") or []) if ev in CANONICAL_LEGAL_EVENTS
        ]
        # Hợp nhất sự kiện hợp lệ (ưu tiên giữ kết quả tất định + bổ sung từ LLM, tối đa 2)
        merged_events = list(dict.fromkeys(base.legal_events + llm_events))[:2] or base.legal_events

        # Chỉ nhận ngày từ LLM nếu khớp định dạng YYYY-MM-DD và rule chưa tìm thấy ngày tường minh
        ev_date = base.event_date
        raw_ev_date = parsed.get("event_date")
        if (
            not base.is_date_explicit
            and isinstance(raw_ev_date, str)
            and re.fullmatch(r"20\d{2}-\d{2}-\d{2}", raw_ev_date)
        ):
            ev_date = raw_ev_date

        cmp_date = base.comparison_date
        raw_cmp = parsed.get("comparison_date")
        if (
            cmp_date is None
            and intent == "TEMPORAL_COMPARISON"
            and isinstance(raw_cmp, str)
            and re.fullmatch(r"20\d{2}-\d{2}-\d{2}", raw_cmp)
            and raw_cmp != ev_date
        ):
            cmp_date = raw_cmp

        llm_facts = [
            str(f).strip()
            for f in (parsed.get("extracted_facts") or [])
            if isinstance(f, str) and f.strip()
        ]
        merged_facts = list(dict.fromkeys(base.extracted_facts + llm_facts))[:10]

        return QueryAnalysis(
            actor_role=actor,
            question_intent=intent,
            legal_events=merged_events,
            event_date=ev_date,
            comparison_date=cmp_date,
            is_date_explicit=base.is_date_explicit or (ev_date != base.event_date),
            extracted_facts=merged_facts,
            mentioned_special_topics=base.mentioned_special_topics,
        )
