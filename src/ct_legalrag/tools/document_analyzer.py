"""Trình đọc & thẩm định rủi ro Hợp đồng lao động / Quyết định (PDF, DOCX, TXT) — Phase 9 (P9.1).

Tách bạch 2 lớp:
  1. Trích xuất văn bản an toàn từ file `.pdf` (`pypdf`), `.docx` (`python-docx` gồm cả bảng biểu)
     và `.txt` (giới hạn 5 MB, báo lỗi rõ ràng nếu PDF scan không có lớp chữ).
  2. Quét rủi ro tất định theo BLLĐ 2019 (hợp nhất 2026), NĐ 145/2020, Luật BHXH 41/2024,
     NĐ 12/2022 và NĐ 74/2024 vs NĐ 293/2025 (lương tối thiểu vùng), trả về trường trích xuất,
     danh sách điều khoản có dấu hiệu trái luật kèm `unit_id` hợp lệ tại `event_date`.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from ct_legalrag.tools.calculator import get_minimum_wage

MAX_DOCUMENT_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@dataclass
class DocumentRiskFinding:
    finding_id: str
    severity: Literal["HIGH", "MEDIUM", "LOW"]
    title: str
    excerpt: str
    explanation: str
    legal_basis: str
    citation_unit_id: str
    recommendation: str


@dataclass
class DocumentAuditDraft:
    doc_kind: str
    extracted_fields: dict[str, str] = field(default_factory=dict)
    findings: list[DocumentRiskFinding] = field(default_factory=list)
    overall_risk: Literal["HIGH", "MEDIUM", "LOW"] = "LOW"
    summary_vi: str = ""


def extract_document_text(filename: str, content: bytes) -> tuple[str, dict[str, Any]]:
    """Đọc toàn văn từ `.pdf`, `.docx` hoặc `.txt` và trả về `(text, metadata)`."""
    if not content:
        raise ValueError("Tệp tải lên rỗng, không có dữ liệu.")
    if len(content) > MAX_DOCUMENT_BYTES:
        raise ValueError("Dung lượng tệp vượt quá giới hạn tối đa 5 MB.")

    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Định dạng '{ext or 'không xác định'}' chưa được hỗ trợ. Vui lòng chọn tệp .pdf, .docx hoặc .txt."
        )

    if ext == ".txt":
        text = ""
        for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
            try:
                text = content.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        text = text.strip()
        if len(text) < 20:
            raise ValueError("Nội dung tệp văn bản quá ngắn để thẩm định pháp lý.")
        return text, {"file_type": "txt", "char_count": len(text), "sections": text.count("\n") + 1}

    if ext == ".docx":
        from docx import Document

        doc = Document(io.BytesIO(content))
        parts: list[str] = []
        for p in doc.paragraphs:
            t = (p.text or "").strip()
            if t:
                parts.append(t)
        for tbl in doc.tables:
            for row in tbl.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells if c.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        text = "\n".join(parts).strip()
        if len(text) < 20:
            raise ValueError("Không trích xuất được nội dung văn bản từ tệp DOCX.")
        return text, {"file_type": "docx", "char_count": len(text), "sections": len(parts)}

    # .pdf
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(content))
    pages_text: list[str] = []
    for page in reader.pages:
        pt = (page.extract_text() or "").strip()
        if pt:
            pages_text.append(pt)
    text = "\n\n".join(pages_text).strip()
    if len(text) < 20:
        raise ValueError(
            "Không đọc được chữ từ tệp PDF (có thể là bản scan ảnh chưa nhận dạng OCR). "
            "Vui lòng tải tệp PDF có lớp văn bản hoặc bản DOCX/TXT."
        )
    return text, {"file_type": "pdf", "char_count": len(text), "sections": len(reader.pages)}


def _snippet_around(text: str, start: int, end: int, radius: int = 110) -> str:
    lo = max(0, start - radius)
    hi = min(len(text), end + radius)
    snip = re.sub(r"\s+", " ", text[lo:hi]).strip()
    if lo > 0:
        snip = "..." + snip
    if hi < len(text):
        snip = snip + "..."
    return snip


def _detect_doc_kind(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ("quyết định sa thải", "quyết định xử lý kỷ luật", "kỷ luật sa thải")):
        return "Quyết định xử lý kỷ luật / sa thải"
    if any(k in low for k in ("thông báo chấm dứt", "quyết định chấm dứt hợp đồng", "thôi việc")):
        return "Thông báo / Quyết định chấm dứt HĐLĐ"
    if "phụ lục hợp đồng" in low:
        return "Phụ lục hợp đồng lao động"
    if "hợp đồng thử việc" in low:
        return "Hợp đồng thử việc"
    if "hợp đồng lao động" in low:
        return "Hợp đồng lao động"
    return "Tài liệu pháp lý lao động"


def _parse_salary_vnd(text: str) -> int | None:
    """Trích xuất mức lương cơ bản/tháng từ văn bản hợp đồng."""
    # Ưu tiên cụm đứng ngay sau "mức lương" / "tiền lương" / "lương chính" / "lương cơ bản"
    m_tr = re.search(
        r"(?:mức\s+lương|tiền\s+lương|lương\s+(?:chính|cơ\s+bản|tháng))[^.\n]{0,45}?(\d+(?:[.,]\d+)?)\s*(?:triệu|tr\b)",
        text,
        re.IGNORECASE,
    )
    if m_tr:
        return int(round(float(m_tr.group(1).replace(",", ".")) * 1_000_000))
    m_vnd = re.search(
        r"(?:mức\s+lương|tiền\s+lương|lương\s+(?:chính|cơ\s+bản|tháng))[^.\n]{0,45}?(\d{1,3}(?:[.,]\d{3}){2,})\s*(?:đồng|vnđ|vnd|đ\b)?",
        text,
        re.IGNORECASE,
    )
    if m_vnd:
        digits = re.sub(r"[.,]", "", m_vnd.group(1))
        val = int(digits)
        if 500_000 <= val <= 500_000_000:
            return val
    return None


def _detect_region(text: str) -> int:
    low = text.lower()
    if re.search(r"vùng\s*(?:iv|4)\b", low):
        return 4
    if re.search(r"vùng\s*(?:iii|3)\b", low):
        return 3
    if re.search(r"vùng\s*(?:ii|2)\b", low):
        return 2
    if any(k in low for k in ("hà nội", "tp. hcm", "tp.hcm", "hồ chí minh", "bình dương", "đồng nai", "hải phòng")):
        return 1
    return 1


def analyze_labor_document(text: str, *, event_date: str = "2026-05-10") -> DocumentAuditDraft:
    """Trích xuất trường cốt lõi và rà soát điều khoản có dấu hiệu trái luật trong tài liệu."""
    doc_kind = _detect_doc_kind(text)
    low = text.lower()
    fields: dict[str, str] = {"Loại tài liệu": doc_kind}
    findings: list[DocumentRiskFinding] = []

    # --- Trích xuất trường cơ bản ---
    if "không xác định thời hạn" in low:
        fields["Loại hợp đồng"] = "Không xác định thời hạn"
    elif "xác định thời hạn" in low:
        m_dur = re.search(r"(\d+)\s*(tháng|năm)", low)
        fields["Loại hợp đồng"] = (
            f"Xác định thời hạn ({m_dur.group(1)} {m_dur.group(2)})" if m_dur else "Xác định thời hạn"
        )
    elif "thử việc" in low:
        fields["Loại hợp đồng"] = "Thỏa thuận / Hợp đồng thử việc"

    salary_vnd = _parse_salary_vnd(text)
    if salary_vnd is not None:
        fields["Mức lương ghi nhận"] = f"{salary_vnd:,} đồng/tháng".replace(",", ".")

    m_prob_days = re.search(r"thử việc[^.\n]{0,40}?(\d+)\s*(ngày|tháng)", text, re.IGNORECASE)
    if m_prob_days:
        fields["Thời gian thử việc"] = f"{m_prob_days.group(1)} {m_prob_days.group(2)}"

    m_prob_pct = re.search(r"(?:lương\s+thử\s+việc|thử\s+việc[^.\n]{0,40}?)(\d{2,3})\s*%", text, re.IGNORECASE)
    if m_prob_pct:
        fields["Mức lương thử việc"] = f"{m_prob_pct.group(1)}% lương chính thức"

    m_notice = re.search(r"báo\s+trước[^.\n]{0,30}?(\d+)\s*ngày", text, re.IGNORECASE)
    if m_notice:
        fields["Thời hạn báo trước ghi nhận"] = f"{m_notice.group(1)} ngày"

    # --- 10 luật quét rủi ro tất định ---

    # R1: Giữ bản chính giấy tờ tùy thân / văn bằng / đặt cọc tiền (Điều 17 BLLĐ)
    m_hold = re.search(
        r"(?:giữ\s+bản\s+(?:chính|gốc)[^.\n]{0,50}(?:cccd|cmnd|căn\s+cước|bằng\s+cấp|văn\s+bằng|chứng\s+chỉ|giấy\s+tờ)|"
        r"(?:đặt\s+cọc|ký\s+quỹ|nộp\s+tiền\s+bảo\s+đảm)[^.\n]{0,50}(?:hợp\s+đồng|thực\s+hiện|tuyển\s+dụng))",
        text,
        re.IGNORECASE,
    )
    if m_hold:
        findings.append(
            DocumentRiskFinding(
                finding_id="R_HOLD_DOCS_OR_DEPOSIT",
                severity="HIGH",
                title="Điều khoản giữ giấy tờ gốc hoặc yêu cầu đặt cọc tiền (Hành vi bị nghiêm cấm)",
                excerpt=_snippet_around(text, m_hold.start(), m_hold.end()),
                explanation=(
                    "Pháp luật nghiêm cấm NSDLĐ giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ hoặc "
                    "yêu cầu NLĐ thực hiện biện pháp bảo đảm bằng tiền/tài sản khác cho việc thực hiện HĐLĐ."
                ),
                legal_basis="Điều 17 BLLĐ 2019 & Điều 9 Nghị định 12/2022/NĐ-CP",
                citation_unit_id="45-2019-QH14:v2021:Art17",
                recommendation="Yêu cầu xóa bỏ hoàn toàn điều khoản giữ bản chính giấy tờ/đặt cọc tiền trước khi ký.",
            )
        )

    # R2: Thời gian thử việc vượt trần (Điều 25 BLLĐ)
    if m_prob_days:
        qty = int(m_prob_days.group(1))
        unit = m_prob_days.group(2).lower()
        days_eq = qty * 30 if "tháng" in unit else qty
        is_mgr = any(k in low for k in ("quản lý doanh nghiệp", "giám đốc", "tổng giám đốc"))
        max_days = 180 if is_mgr else 60
        if days_eq > max_days:
            findings.append(
                DocumentRiskFinding(
                    finding_id="R_PROBATION_DURATION_EXCEEDED",
                    severity="HIGH",
                    title=f"Thời gian thử việc ({qty} {unit}) vượt mức trần luật định ({max_days} ngày)",
                    excerpt=_snippet_around(text, m_prob_days.start(), m_prob_days.end()),
                    explanation=(
                        "Thời gian thử việc tối đa là 60 ngày đối với công việc cần trình độ từ cao đẳng trở lên, "
                        "30 ngày đối với trung cấp/công nhân kỹ thuật, 06 ngày làm việc với công việc khác "
                        "(chỉ người quản lý doanh nghiệp theo Luật Doanh nghiệp mới tối đa 180 ngày)."
                    ),
                    legal_basis="Điều 25 Bộ luật Lao động 2019",
                    citation_unit_id="45-2019-QH14:v2021:Art25",
                    recommendation=f"Điều chỉnh thời gian thử việc về tối đa {max_days} ngày (hoặc 30/6 ngày tùy trình độ vị trí).",
                )
            )

    # R3: Lương thử việc dưới 85% (Điều 26 BLLĐ)
    if m_prob_pct:
        pct = int(m_prob_pct.group(1))
        if pct < 85:
            findings.append(
                DocumentRiskFinding(
                    finding_id="R_PROBATION_SALARY_BELOW_85",
                    severity="HIGH",
                    title=f"Mức lương thử việc ({pct}%) thấp hơn mức tối thiểu 85% theo luật",
                    excerpt=_snippet_around(text, m_prob_pct.start(), m_prob_pct.end()),
                    explanation="Tiền lương trong thời gian thử việc phải ít nhất bằng 85% mức lương của công việc đó.",
                    legal_basis="Điều 26 Bộ luật Lao động 2019",
                    citation_unit_id="45-2019-QH14:v2021:Art26",
                    recommendation="Nâng tỷ lệ lương thử việc lên tối thiểu 85% mức lương chính thức.",
                )
            )

    # R4: Phạt tiền, cắt lương thay xử lý kỷ luật (Điều 127 BLLĐ & NĐ 12/2022)
    m_fine = re.search(
        r"(?:phạt\s+tiền|cắt\s+lương|trừ\s+\d+%?\s*(?:tiền\s+)?lương|khấu\s+trừ\s+lương\s+khi\s+(?:vi\s+phạm|đi\s+muộn|nghỉ))",
        text,
        re.IGNORECASE,
    )
    if m_fine:
        findings.append(
            DocumentRiskFinding(
                finding_id="R_ILLEGAL_FINE_OR_SALARY_CUT",
                severity="HIGH",
                title="Điều khoản phạt tiền hoặc trừ lương khi vi phạm kỷ luật (Bị nghiêm cấm)",
                excerpt=_snippet_around(text, m_fine.start(), m_fine.end()),
                explanation=(
                    "Khoản 2 Điều 127 BLLĐ nghiêm cấm dùng hình thức phạt tiền, cắt lương thay việc xử lý kỷ luật lao động. "
                    "Doanh nghiệp vi phạm có thể bị xử phạt hành chính 20–40 triệu đồng (đối với tổ chức) theo NĐ 12/2022."
                ),
                legal_basis="Khoản 2 Điều 127 BLLĐ 2019 & Điều 19 Nghị định 12/2022/NĐ-CP",
                citation_unit_id="45-2019-QH14:v2021:Art127",
                recommendation="Xóa điều khoản phạt tiền/trừ lương; chỉ áp dụng các hình thức kỷ luật hợp pháp tại Điều 124.",
            )
        )

    # R5: Ép làm thêm giờ bắt buộc hoặc vượt trần 40 giờ/tháng (Điều 107 BLLĐ)
    m_ot_force = re.search(
        r"(?:bắt\s+buộc\s+(?:phải\s+)?làm\s+thêm\s+giờ|không\s+được\s+từ\s+chối\s+làm\s+thêm|"
        r"làm\s+thêm\s+(?:tối\s+đa\s+)?([4-9]\d|\d{3})\s*giờ\s*/\s*tháng|"
        r"làm\s+thêm\s+([5-9]|\d{2})\s*giờ\s*/\s*ngày)",
        text,
        re.IGNORECASE,
    )
    if m_ot_force:
        findings.append(
            DocumentRiskFinding(
                finding_id="R_OVERTIME_COERCION_OR_CAP",
                severity="HIGH",
                title="Điều khoản làm thêm giờ có dấu hiệu ép buộc hoặc vượt trần luật định",
                excerpt=_snippet_around(text, m_ot_force.start(), m_ot_force.end()),
                explanation=(
                    "Tổ chức làm thêm giờ phải được sự đồng ý của NLĐ (trừ trường hợp đặc biệt Điều 108) và "
                    "không vượt quá 50% giờ làm bình thường/ngày, 40 giờ/tháng, 200 giờ/năm (hoặc 300 giờ/năm ngành đặc thù)."
                ),
                legal_basis="Điều 107, Điều 108 BLLĐ 2019 & Điều 59, 60 NĐ 145/2020/NĐ-CP",
                citation_unit_id="45-2019-QH14:v2021:Art107",
                recommendation="Sửa thành làm thêm giờ trên cơ sở thỏa thuận tự nguyện và đúng trần 40 giờ/tháng.",
            )
        )

    # R6: Lương thỏa thuận thấp hơn lương tối thiểu vùng tại event_date (NĐ 74/2024 vs NĐ 293/2025)
    if salary_vnd is not None:
        reg = _detect_region(text)
        mw = get_minimum_wage(reg, event_date)
        if salary_vnd < mw["monthly_vnd"]:
            mw_uid = "293-2025-ND-CP:v2026:Art03" if event_date >= "2026-01-01" else "74-2024-ND-CP:v2024:Art03"
            findings.append(
                DocumentRiskFinding(
                    finding_id="R_BELOW_MINIMUM_WAGE",
                    severity="HIGH",
                    title=f"Mức lương ({salary_vnd:,}đ) thấp hơn lương tối thiểu Vùng {reg} ({mw['monthly_vnd']:,}đ)".replace(
                        ",", "."
                    ),
                    excerpt=f"Mức lương trích xuất: {salary_vnd:,} đồng/tháng (đối chiếu mốc {event_date}).".replace(
                        ",", "."
                    ),
                    explanation=(
                        f"Theo {mw['doc_code']} áp dụng tại mốc {event_date}, mức lương tối thiểu Vùng {reg} là "
                        f"{mw['monthly_vnd']:,} đồng/tháng. Mức lương theo công việc/chức danh không được thấp hơn mức này."
                    ).replace(",", "."),
                    legal_basis=f"Điều 90 BLLĐ 2019 & Điều 3 {mw['doc_code']}",
                    citation_unit_id=mw_uid,
                    recommendation=f"Điều chỉnh mức lương tối thiểu bằng hoặc cao hơn {mw['monthly_vnd']:,} đồng/tháng.".replace(
                        ",", "."
                    ),
                )
            )

    # R7: Né đóng BHXH bắt buộc (Luật BHXH 41/2024 & Điều 168 BLLĐ)
    m_no_bhxh = re.search(
        r"(?:không\s+(?:đóng|tham\s+gia)\s+bhxh|không\s+(?:đóng|tham\s+gia)\s+bảo\s+hiểm\s+xã\s+hội|"
        r"tự\s+lo\s+bảo\s+hiểm\s+xã\s+hội|gộp\s+tiền\s+bhxh\s+vào\s+lương)",
        text,
        re.IGNORECASE,
    )
    if m_no_bhxh:
        findings.append(
            DocumentRiskFinding(
                finding_id="R_EVADE_SOCIAL_INSURANCE",
                severity="HIGH",
                title="Thỏa thuận không tham gia / gộp BHXH bắt buộc vào lương (Trái luật với HĐ ≥ 1 tháng)",
                excerpt=_snippet_around(text, m_no_bhxh.start(), m_no_bhxh.end()),
                explanation=(
                    "NLĐ làm việc theo HĐLĐ xác định thời hạn từ đủ 01 tháng trở lên thuộc đối tượng tham gia BHXH bắt buộc; "
                    "hai bên không được thỏa thuận miễn trừ nghĩa vụ đóng BHXH bắt buộc."
                ),
                legal_basis="Điều 168 BLLĐ 2019 & Điều 2 Luật BHXH 41/2024/QH15",
                citation_unit_id="41-2024-QH15:v2025:Art02",
                recommendation="Yêu cầu ghi rõ nghĩa vụ tham gia BHXH, BHYT, BHTN đầy đủ theo tỷ lệ luật định.",
            )
        )

    # R8: Thời hạn báo trước bất lợi cho NLĐ (VD: bắt NLĐ báo trước > 45 ngày — Điều 35 BLLĐ)
    if m_notice:
        ndays = int(m_notice.group(1))
        ctx_notice = _snippet_around(text, m_notice.start(), m_notice.end(), radius=90).lower()
        if ndays > 45 and any(k in ctx_notice for k in ("người lao động", "bên b", "nhân viên", "nghỉ việc")):
            findings.append(
                DocumentRiskFinding(
                    finding_id="R_EXCESSIVE_EMPLOYEE_NOTICE",
                    severity="MEDIUM",
                    title=f"Yêu cầu NLĐ báo trước {ndays} ngày vượt khung thông thường (30–45 ngày)",
                    excerpt=_snippet_around(text, m_notice.start(), m_notice.end()),
                    explanation=(
                        "Theo Điều 35 BLLĐ 2019, NLĐ chỉ cần báo trước tối đa 45 ngày (HĐ không xác định thời hạn) "
                        "hoặc 30 ngày (HĐ 12–36 tháng), trừ một số ngành nghề/công việc đặc thù tại Điều 7 NĐ 145/2020 (120 ngày)."
                    ),
                    legal_basis="Khoản 1 Điều 35 BLLĐ 2019 & Điều 7 NĐ 145/2020/NĐ-CP",
                    citation_unit_id="45-2019-QH14:v2021:Art35",
                    recommendation="Kiểm tra vị trí có thuộc danh mục ngành nghề đặc thù (Điều 7 NĐ 145) không; nếu không, giảm về đúng 30/45 ngày.",
                )
            )

    # R9: Sa thải vì lý do ngoài Điều 125 (KPI, từ chối tăng ca, đi muộn...)
    m_dismiss = re.search(
        r"(?:sa\s+thải[^.\n]{0,80}(?:không\s+đạt\s+kpi|từ\s+chối\s+làm\s+thêm|đi\s+(?:làm\s+)?muộn|không\s+hoàn\s+thành\s+công\s+việc))",
        text,
        re.IGNORECASE,
    )
    if m_dismiss:
        findings.append(
            DocumentRiskFinding(
                finding_id="R_UNLAWFUL_DISMISSAL_GROUND",
                severity="HIGH",
                title="Căn cứ sa thải không nằm trong danh mục luật định tại Điều 125 BLLĐ",
                excerpt=_snippet_around(text, m_dismiss.start(), m_dismiss.end()),
                explanation=(
                    "Hình thức kỷ luật sa thải chỉ được áp dụng trong các trường hợp liệt kê chặt chẽ tại Điều 125 BLLĐ 2019. "
                    "Không đạt KPI, đi muộn hoặc từ chối làm thêm giờ không tự động là căn cứ sa thải."
                ),
                legal_basis="Điều 125 & Điều 122 Bộ luật Lao động 2019",
                citation_unit_id="45-2019-QH14:v2021:Art125",
                recommendation="Loại bỏ căn cứ sa thải trái luật; nếu đánh giá không hoàn thành công việc phải áp dụng quy chế & thủ tục đơn phương tại Điều 36.",
            )
        )

    # R10: Điều khoản hạn chế chuyển việc / không cạnh tranh / bồi hoàn đào tạo mơ hồ
    m_nca = re.search(
        r"(?:không\s+được\s+làm\s+việc\s+cho\s+(?:đối\s+thủ|công\s+ty\s+cùng\s+ngành)|thỏa\s+thuận\s+không\s+cạnh\s+tranh|"
        r"bồi\s+thường\s+chi\s+phí\s+đào\s+tạo)",
        text,
        re.IGNORECASE,
    )
    if m_nca:
        findings.append(
            DocumentRiskFinding(
                finding_id="R_NON_COMPETE_OR_TRAINING_CLAUSE",
                severity="MEDIUM",
                title="Điều khoản hạn chế cạnh tranh hoặc bồi hoàn chi phí đào tạo cần rà soát kỹ",
                excerpt=_snippet_around(text, m_nca.start(), m_nca.end()),
                explanation=(
                    "Việc hoàn trả chi phí đào tạo chỉ hợp pháp khi có hợp đồng đào tạo nghề rõ ràng kèm chứng từ hợp lệ "
                    "theo Điều 62 BLLĐ; điều khoản bảo vệ bí mật kinh doanh/công nghệ phải phù hợp Điều 21 BLLĐ và quyền tự do chọn việc làm."
                ),
                legal_basis="Khoản 2 Điều 21 & Điều 62 Bộ luật Lao động 2019",
                citation_unit_id="45-2019-QH14:v2021:Art62",
                recommendation="Yêu cầu tách bạch phạm vi bí mật kinh doanh, thời hạn áp dụng và chứng từ chi phí đào tạo thực tế.",
            )
        )

    # Tổng hợp mức độ rủi ro
    if any(f.severity == "HIGH" for f in findings):
        overall: Literal["HIGH", "MEDIUM", "LOW"] = "HIGH"
    elif findings:
        overall = "MEDIUM"
    else:
        overall = "LOW"

    if findings:
        hi_cnt = sum(1 for f in findings if f.severity == "HIGH")
        med_cnt = sum(1 for f in findings if f.severity == "MEDIUM")
        summary_vi = (
            f"Đã rà soát **{doc_kind}** tại mốc hiệu lực `{event_date}`: phát hiện **{len(findings)} dấu hiệu rủi ro** "
            f"({hi_cnt} mức Cao, {med_cnt} mức Trung bình) cần thương lượng chỉnh sửa hoặc đối chiếu kỹ trước khi ký/thực hiện."
        )
    else:
        summary_vi = (
            f"Đã rà soát sơ bộ **{doc_kind}** tại mốc `{event_date}`: chưa phát hiện điều khoản cấm hiển nhiên "
            f"trong 10 nhóm rủi ro trọng tâm. Tuy nhiên cần kiểm tra đầy đủ các nội dung bắt buộc tại Điều 21 BLLĐ 2019 "
            f"và đối chiếu tình huống thực tế."
        )

    return DocumentAuditDraft(
        doc_kind=doc_kind,
        extracted_fields=fields,
        findings=findings,
        overall_risk=overall,
        summary_vi=summary_vi,
    )
