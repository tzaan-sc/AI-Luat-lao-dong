"""Lớp ẩn danh thông tin định danh cá nhân (PII Shield — Phase 9, P9.4).

Tự động phát hiện và thay thế dữ liệu nhạy cảm (CCCD/CMND, SĐT, email, mã số thuế,
số tài khoản ngân hàng, họ tên cụ thể, tên công ty cụ thể) bằng nhãn ẩn danh
trước khi gửi nội dung tới LLM cloud API, đồng thời hỗ trợ khôi phục nguyên bản
khi hiển thị kết quả lại cho người dùng.

Nguyên tắc an toàn pháp lý:
  - TUYỆT ĐỐI không che ngày tháng (`10/05/2026`, `2026-05-10`), số hiệu văn bản
    (`45/2019/QH14`, `145/2020/NĐ-CP`), mức lương (`15 triệu`, `5.310.000`) hay
    điều khoản luật (`Điều 125`, `4 giờ/ngày`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class PIIMaskResult:
    masked_text: str
    mapping: dict[str, str] = field(default_factory=dict)  # placeholder -> original
    counts_by_type: dict[str, int] = field(default_factory=dict)

    @property
    def total_masked(self) -> int:
        return len(self.mapping)


_RE_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_RE_CCCD_CUED = re.compile(
    r"((?:cccd|cmnd|căn cước(?:\s+công dân)?|số định danh(?:\s+cá nhân)?)\s*(?:số|:)?\s*)(\d{9,12})\b",
    re.IGNORECASE,
)
_RE_CCCD_BARE = re.compile(r"(?<!\d)(0\d{11})(?!\d)")
_RE_MST_CUED = re.compile(
    r"((?:mã số thuế|mst)\s*(?:số|:)?\s*)(\d{10}(?:-\d{3})?)\b",
    re.IGNORECASE,
)
_RE_BANK_CUED = re.compile(
    r"((?:số tài khoản|stk|tài khoản ngân hàng)\s*(?:số|:)?\s*)(\d{8,16})\b",
    re.IGNORECASE,
)
_RE_PHONE = re.compile(
    r"(?<!\d)((?:\+84|84|0)(?:3|5|7|8|9)(?:[\s.\-]?\d){8})(?!\d)"
)

# Họ tên tiếng Việt có từ dẫn rõ ràng (2–4 từ viết hoa chữ cái đầu, không bắt "nhân viên B" hay "Công ty A")
_VN_CAP_WORD = r"[A-ZĐÀÁẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÈÉẺẼẸÊẾỀỂỄỆÌÍỈĨỊÒÓỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÙÚỦŨỤƯỨỪỬỮỰỲÝỶỸỴ][a-zđàáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỈĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]+"
_RE_PERSON_CUED = re.compile(
    rf"(\b(?:ông|bà|anh|chị|nhân viên|người lao động|họ và tên|họ tên)\s*:?\s+)({_VN_CAP_WORD}(?:\s+{_VN_CAP_WORD}){{1,3}})"
    r"(?=[\s,.;:!?()/\n]|$)",
    re.IGNORECASE,
)
_RE_COMPANY_CUED = re.compile(
    r"\b(Công ty\s+(?:TNHH|Cổ phần|CP|Trách nhiệm hữu hạn)(?:\s+(?:MTV|Một thành viên|Thương mại|Dịch vụ|Sản xuất|Đầu tư|Công nghệ|Xây dựng|Xuất nhập khẩu))?(?:\s+[A-ZĐÀ-Ỹ0-9][A-Za-zĐđÀ-ỹ0-9&-]{1,}){1,4})",
)

_PERSON_STOPWORDS = {
    "Bộ Luật",
    "Nghị Định",
    "Thông Tư",
    "Việt Nam",
    "Hợp Đồng",
    "Lao Động",
    "Bảo Hiểm",
    "Công Ty",
    "Chính Phủ",
    "Quốc Hội",
    "Tòa Án",
}


def mask_pii(text: str) -> PIIMaskResult:
    """Ẩn danh dữ liệu nhạy cảm trong `text` thành nhãn có thể khôi phục."""
    if not text:
        return PIIMaskResult(masked_text=text)

    reverse_map: dict[str, str] = {}  # original -> placeholder
    mapping: dict[str, str] = {}  # placeholder -> original
    counts: dict[str, int] = {}

    def _register(kind: str, raw_val: str) -> str:
        clean = raw_val.strip()
        if clean in reverse_map:
            return reverse_map[clean]
        idx = counts.get(kind, 0) + 1
        counts[kind] = idx
        token = f"[{kind}_{idx}]"
        reverse_map[clean] = token
        mapping[token] = clean
        return token

    out = text

    # 1. Email
    out = _RE_EMAIL.sub(lambda m: _register("EMAIL", m.group(0)), out)

    # 2. CCCD / CMND có từ dẫn + CCCD 12 số bắt đầu bằng 0
    out = _RE_CCCD_CUED.sub(lambda m: f"{m.group(1)}{_register('CCCD', m.group(2))}", out)
    out = _RE_CCCD_BARE.sub(lambda m: _register("CCCD", m.group(1)), out)

    # 3. Mã số thuế & Số tài khoản ngân hàng (chỉ khi có từ dẫn)
    out = _RE_MST_CUED.sub(lambda m: f"{m.group(1)}{_register('MST', m.group(2))}", out)
    out = _RE_BANK_CUED.sub(lambda m: f"{m.group(1)}{_register('STK', m.group(2))}", out)

    # 4. Số điện thoại Việt Nam
    def _sub_phone(m: re.Match[str]) -> str:
        raw = m.group(1)
        digits = re.sub(r"\D", "", raw)
        if len(digits) in (10, 11):
            return _register("SDT", raw)
        return raw

    out = _RE_PHONE.sub(_sub_phone, out)

    # 5. Tên công ty cụ thể (Công ty TNHH / Cổ phần ...)
    def _sub_company(m: re.Match[str]) -> str:
        raw = m.group(1).strip()
        # Chỉ ẩn danh nếu tên công ty có ít nhất 1 danh từ riêng sau loại hình
        if len(raw.split()) >= 3:
            return _register("CONG_TY", raw)
        return raw

    out = _RE_COMPANY_CUED.sub(_sub_company, out)

    # 6. Họ tên cá nhân có từ dẫn (tránh bắt cụm danh từ luật)
    def _sub_person(m: re.Match[str]) -> str:
        prefix = m.group(1)
        name = m.group(2).strip()
        if any(sw in name for sw in _PERSON_STOPWORDS):
            return m.group(0)
        return f"{prefix}{_register('HO_TEN', name)}"

    out = _RE_PERSON_CUED.sub(_sub_person, out)

    return PIIMaskResult(masked_text=out, mapping=mapping, counts_by_type=counts)


def unmask_pii(text: str, mapping: dict[str, str]) -> str:
    """Khôi phục lại thông tin gốc từ các nhãn ẩn danh trong câu trả lời."""
    if not text or not mapping:
        return text
    out = text
    # Thay theo thứ tự khóa dài trước để tránh va chạm
    for placeholder, original in sorted(mapping.items(), key=lambda kv: len(kv[0]), reverse=True):
        out = out.replace(placeholder, original)
    return out
