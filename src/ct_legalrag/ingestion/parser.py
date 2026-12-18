"""Parser văn bản quy phạm pháp luật Việt Nam có nhận thức phiên bản & thời gian.

Chuyển đổi toàn văn 7 văn bản trong `data/raw/` thành tập đơn vị điều khoản chuẩn hóa
(`data/processed/legal_units.jsonl`) tuân thủ nghiêm ngặt `data/schemas/legal_document_schema.json`:
  - Cây phân cấp: Chương -> Mục -> Điều (Article) -> Khoản (Clause) -> Điểm (Point)
  - Không ghi đè điều khoản bị sửa đổi: giữ nguyên bản cũ (`status="amended"`, có `effective_to`)
    và tạo bản mới (`v2026-01` hoặc `v2026-07`, `status="active"`).
  - Sinh `unit_id` chuẩn hóa (`<DOC_CODE>:<VERSION_TAG>:Art<NN>[:Cl<MM>][:Pt<x>]`), `context_header`
    giàu ngữ cảnh cho BGE-M3 và `topic_tags` theo phạm vi Chấm dứt HĐLĐ.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Thứ tự chuẩn các Điểm trong kỹ thuật lập pháp Việt Nam (không dùng f, j, w, z)
VN_POINT_ORDER = [
    "a", "b", "c", "d", "đ", "e", "g", "h", "i", "k", "l", "m",
    "n", "o", "p", "q", "r", "s", "t", "u", "v", "x", "y",
]
VN_POINT_RANK = {ch: idx for idx, ch in enumerate(VN_POINT_ORDER)}

ROMAN_NUMERALS = [
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
    "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX",
]


@dataclass(frozen=True)
class StatuteConfig:
    doc_code: str
    doc_title: str
    doc_type: str
    version_tag: str
    issued_date: str
    effective_from: str
    effective_to: str | None
    status: str
    amending_doc_code: str | None
    source_url: str
    filename: str
    expected_articles: int


STATUTE_CONFIGS: list[StatuteConfig] = [
    StatuteConfig(
        doc_code="45-2019-QH14",
        doc_title="Bộ luật Lao động 2019",
        doc_type="Code",
        version_tag="v2021",
        issued_date="2019-11-20",
        effective_from="2021-01-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=198540",
        filename="45-2019-QH14.txt",
        expected_articles=220,
    ),
    StatuteConfig(
        doc_code="145-2020-ND-CP",
        doc_title="Nghị định 145/2020/NĐ-CP quy định chi tiết và hướng dẫn thi hành một số điều của Bộ luật Lao động",
        doc_type="Decree",
        version_tag="v2021",
        issued_date="2020-12-14",
        effective_from="2021-02-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=201967",
        filename="145-2020-ND-CP.txt",
        expected_articles=115,
    ),
    StatuteConfig(
        doc_code="38-2013-QH13",
        doc_title="Luật Việc làm 2013",
        doc_type="Law",
        version_tag="v2015",
        issued_date="2013-11-16",
        effective_from="2015-01-01",
        effective_to="2025-12-31",
        status="repealed",
        amending_doc_code="74-2025-QH15",
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=171410",
        filename="38-2013-QH13.txt",
        expected_articles=62,
    ),
    StatuteConfig(
        doc_code="74-2025-QH15",
        doc_title="Luật Việc làm 2025",
        doc_type="Law",
        version_tag="v2026",
        issued_date="2025-06-16",
        effective_from="2026-01-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=214560",
        filename="74-2025-QH15.txt",
        expected_articles=55,
    ),
    StatuteConfig(
        doc_code="337-2025-ND-CP",
        doc_title="Nghị định 337/2025/NĐ-CP quy định về hợp đồng lao động điện tử",
        doc_type="Decree",
        version_tag="v2026",
        issued_date="2025-12-24",
        effective_from="2026-01-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=216284",
        filename="337-2025-ND-CP.txt",
        expected_articles=30,
    ),
    StatuteConfig(
        doc_code="10-2012-QH13",
        doc_title="Bộ luật Lao động 2012",
        doc_type="Code",
        version_tag="v2013",
        issued_date="2012-06-18",
        effective_from="2013-05-01",
        effective_to="2020-12-31",
        status="repealed",
        amending_doc_code="45-2019-QH14",
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=164627",
        filename="10-2012-QH13.txt",
        expected_articles=242,
    ),
    # --- Corpus v2 (Phase 7 — P7.3): 7 văn bản thực tiễn mở rộng ---
    StatuteConfig(
        doc_code="41-2024-QH15",
        doc_title="Luật Bảo hiểm xã hội 2024",
        doc_type="Law",
        version_tag="v2025",
        issued_date="2024-06-29",
        effective_from="2025-07-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=211199",
        filename="41-2024-QH15.txt",
        expected_articles=141,
    ),
    StatuteConfig(
        doc_code="12-2022-ND-CP",
        doc_title="Nghị định 12/2022/NĐ-CP quy định xử phạt vi phạm hành chính trong lĩnh vực lao động, bảo hiểm xã hội",
        doc_type="Decree",
        version_tag="v2022",
        issued_date="2022-01-17",
        effective_from="2022-01-17",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=205182",
        filename="12-2022-ND-CP.txt",
        expected_articles=64,
    ),
    StatuteConfig(
        doc_code="74-2024-ND-CP",
        doc_title="Nghị định 74/2024/NĐ-CP quy định mức lương tối thiểu đối với người lao động (2024–2025)",
        doc_type="Decree",
        version_tag="v2024",
        issued_date="2024-06-30",
        effective_from="2024-07-01",
        effective_to="2025-12-31",
        status="repealed",
        amending_doc_code="293-2025-ND-CP",
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=210536",
        filename="74-2024-ND-CP.txt",
        expected_articles=5,
    ),
    StatuteConfig(
        doc_code="293-2025-ND-CP",
        doc_title="Nghị định 293/2025/NĐ-CP quy định mức lương tối thiểu đối với người lao động từ năm 2026",
        doc_type="Decree",
        version_tag="v2026",
        issued_date="2025-11-10",
        effective_from="2026-01-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=215832",
        filename="293-2025-ND-CP.txt",
        expected_articles=5,
    ),
    StatuteConfig(
        doc_code="84-2015-QH13",
        doc_title="Luật An toàn, vệ sinh lao động 2015",
        doc_type="Law",
        version_tag="v2016",
        issued_date="2015-06-25",
        effective_from="2016-07-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=180606",
        filename="84-2015-QH13.txt",
        expected_articles=93,
    ),
    StatuteConfig(
        doc_code="50-2024-QH15",
        doc_title="Luật Công đoàn 2024",
        doc_type="Law",
        version_tag="v2025",
        issued_date="2024-11-27",
        effective_from="2025-07-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=212478",
        filename="50-2024-QH15.txt",
        expected_articles=37,
    ),
    StatuteConfig(
        doc_code="158-2025-ND-CP",
        doc_title="Nghị định 158/2025/NĐ-CP hướng dẫn thi hành Luật Bảo hiểm xã hội về BHXH bắt buộc",
        doc_type="Decree",
        version_tag="v2025",
        issued_date="2025-06-25",
        effective_from="2025-07-01",
        effective_to=None,
        status="active",
        amending_doc_code=None,
        source_url="https://vanban.chinhphu.vn/?pageid=27160&docid=214189",
        filename="158-2025-ND-CP.txt",
        expected_articles=45,
    ),
]

# 4 Điều của BLLĐ 45/2019/QH14 bị sửa đổi/bổ sung theo bản ký chính thức 18/VBHN-VPQH (12/02/2026)
BLLD_AMENDMENTS: dict[str, dict[str, str]] = {
    "59": {
        "old_effective_to": "2025-12-31",
        "new_version_tag": "v2026-01",
        "new_effective_from": "2026-01-01",
        "new_issued_date": "2025-12-10",
        "amending_doc_code": "124-2025-QH15",
        "source_url": "https://vanban.chinhphu.vn/?pageid=27160&docid=217002",
    },
    "61": {
        "old_effective_to": "2025-12-31",
        "new_version_tag": "v2026-01",
        "new_effective_from": "2026-01-01",
        "new_issued_date": "2025-12-10",
        "amending_doc_code": "124-2025-QH15",
        "source_url": "https://vanban.chinhphu.vn/?pageid=27160&docid=217002",
    },
    "139": {
        "old_effective_to": "2026-06-30",
        "new_version_tag": "v2026-07",
        "new_effective_from": "2026-07-01",
        "new_issued_date": "2025-12-10",
        "amending_doc_code": "113-2025-QH15",
        "source_url": "https://vanban.chinhphu.vn/?pageid=27160&docid=217002",
    },
    "154": {
        "old_effective_to": "2025-12-31",
        "new_version_tag": "v2026-01",
        "new_effective_from": "2026-01-01",
        "new_issued_date": "2025-06-14",
        "amending_doc_code": "71-2025-QH15",
        "source_url": "https://vanban.chinhphu.vn/?pageid=27160&docid=217002",
    },
}

# Ánh xạ Chương/Mục chuẩn cho BLLĐ 2012 (vì bản nguồn HTML gộp subpage không đều thứ tự Chương)
BLLD_2012_CHAPTER_RANGES: list[tuple[int, int, str, str | None]] = [
    (1, 8, "Chương I: Những quy định chung", None),
    (9, 14, "Chương II: Việc làm", None),
    (15, 29, "Chương III: Hợp đồng lao động", "Mục 1: Giao kết hợp đồng lao động"),
    (30, 35, "Chương III: Hợp đồng lao động", "Mục 2: Thực hiện hợp đồng lao động"),
    (36, 49, "Chương III: Hợp đồng lao động", "Mục 3: Sửa đổi, bổ sung, chấm dứt hợp đồng lao động"),
    (50, 52, "Chương III: Hợp đồng lao động", "Mục 4: Hợp đồng lao động vô hiệu"),
    (53, 58, "Chương III: Hợp đồng lao động", "Mục 5: Cho thuê lại lao động"),
    (59, 62, "Chương IV: Học nghề, đào tạo, bồi dưỡng nâng cao trình độ kỹ năng nghề", None),
    (63, 89, "Chương V: Đối thoại tại nơi làm việc, thương lượng tập thể, thỏa ước lao động tập thể", None),
    (90, 103, "Chương VI: Tiền lương", None),
    (104, 117, "Chương VII: Thời giờ làm việc, thời giờ nghỉ ngơi", None),
    (118, 132, "Chương VIII: Kỷ luật lao động, trách nhiệm vật chất", None),
    (133, 152, "Chương IX: An toàn lao động, vệ sinh lao động", None),
    (153, 160, "Chương X: Những quy định riêng đối với lao động nữ", None),
    (161, 185, "Chương XI: Những quy định riêng đối với lao động chưa thành niên và một số lao động khác", None),
    (186, 187, "Chương XII: Bảo hiểm xã hội", None),
    (188, 193, "Chương XIII: Công đoàn", None),
    (194, 234, "Chương XIV: Giải quyết tranh chấp lao động", None),
    (235, 236, "Chương XV: Quản lý nhà nước về lao động", None),
    (237, 239, "Chương XVI: Thanh tra lao động, xử phạt vi phạm pháp luật về lao động", None),
    (240, 242, "Chương XVII: Điều khoản thi hành", None),
]


def format_article_token(article_num: str) -> str:
    """Chuẩn hóa mã Điều trong unit_id: 1..9 -> Art01..Art09, >=10 -> Art10..Art242."""
    m = re.fullmatch(r"(\d+)([a-z]?)", article_num.lower())
    if not m:
        return f"Art{article_num}"
    num = int(m.group(1))
    suffix = m.group(2)
    return f"Art{num:02d}{suffix}" if num < 10 else f"Art{num}{suffix}"


def point_to_ascii_token(point_label: str) -> str:
    lbl = point_label.lower().strip()
    return "dd" if lbl == "đ" else lbl


def make_unit_id(
    doc_code: str,
    version_tag: str,
    article_number: str,
    clause_number: str | None = None,
    point_label: str | None = None,
) -> str:
    uid = f"{doc_code}:{version_tag}:{format_article_token(article_number)}"
    if clause_number is not None:
        uid += f":Cl{clause_number}"
    if point_label is not None:
        uid += f":Pt{point_to_ascii_token(point_label)}"
    return uid


def _strip_footer(lines: list[str]) -> list[str]:
    """Cắt bỏ phần nơi nhận / chữ ký cuối văn bản để không dính vào Điều cuối."""
    footer_re = re.compile(
        r"^(?:Nơi nhận:|TM\.\s*CHÍNH PHỦ|KT\.\s*THỦ TƯỚNG|CHỦ TỊCH QUỐC HỘI|"
        r"Luật này được Quốc hội|Bộ luật này được Quốc hội)"
    )
    out: list[str] = []
    for line in lines:
        if footer_re.match(line):
            break
        out.append(line)
    return out


def _clean_doc_specific_ocr(doc_code: str, raw_text: str) -> str:
    """Sửa có kiểm soát một số lỗi cấu trúc OCR đặc thù từ PDF scan chính phủ."""
    text = unicodedata.normalize("NFC", raw_text).replace("\u200b", "")

    if doc_code == "74-2025-QH15":
        # Tách dính 'Chương INHỮNG QUY ĐỊNH CHUNG' -> 'Chương I\nNHỮNG QUY ĐỊNH CHUNG'
        text = re.sub(
            r"(?m)^(Chương\s+(?:VIII|VII|VI|IV|V|III|II|I))\s*([A-ZÀ-Ỹ]{2,}.*)$",
            r"\1\n\2",
            text,
        )
        text = re.sub(
            r"(?m)^(Mục\s+\d+)\s*([A-ZÀ-Ỹ]{2,}.*)$",
            r"\1\n\2",
            text,
        )

    if doc_code == "337-2025-ND-CP":
        replacements = [
            (", ì Chương H . Ì", "Chương II"),
            (", ChươnglH", "Chương III"),
            ("Chương IV -", "Chương IV"),
            ("Chương V :", "Chương V"),
            (
                "Điều 2. Đôi tượng áp dụng ]. Người lao động",
                "Điều 2. Đối tượng áp dụng\n1. Người lao động",
            ),
            ("c | -2. Người sử dụng lao động", "2. Người sử dụng lao động"),
            ("Điều 3. Giải thích từ ngữ nong 0h nữ HẦ", "Điều 3. Giải thích từ ngữ"),
            ("` ñ Ñ : ` 4 Ì - rà Ì\n", ""),
            ("LẠ ——_m\n", ""),
            ("điện tử và“ - - hợp đồng", "điện tử và hợp đồng"),
            ("is * “2. Hợp đồng lao động", "2. Hợp đồng lao động"),
            ("e 3. Thông tin,-dữ liệu", "3. Thông tin, dữ liệu"),
            (
                "Điều 11. Xây dựng Nền tảng hợp đồng lao động điện tử Xây dựng Nền tảng hợp đồng lao động điện tử bao gồm các hoạt động sau:",
                "Điều 11. Xây dựng Nền tảng hợp đồng lao động điện tử\nXây dựng Nền tảng hợp đồng lao động điện tử bao gồm các hoạt động sau:",
            ),
            ("l 2. Hạ tầng kỹ thuật", "2. Hạ tầng kỹ thuật"),
            ("mm 9\n", ""),
            ("mm mm” =4, Dữ liệu về hợp đồng", "4. Dữ liệu về hợp đồng"),
            ("ủưm | : ˆ ] ]\n", ""),
            ("mm | 14 mm\n", ""),
            ("Điều 21. Trách nhiệm của Nhà cung cấp eContract nộ", "Điều 21. Trách nhiệm của Nhà cung cấp eContract"),
            (".. x.. .. „ x3. Xây dựng, ban hành", "3. Xây dựng, ban hành"),
            ("¬- :. 2: Bộ trưởng, Thủ trưởng", "2. Bộ trưởng, Thủ trưởng"),
            (". .. DKết nối qua giao diện lập trình ứng dụng tiêu chuẩn (APT)", "l) Kết nối qua giao diện lập trình ứng dụng tiêu chuẩn (API)"),
            ("¡) Có chức năng hỗ trợ", "i) Có chức năng hỗ trợ"),
            ("Điều 14. Thu thập, cập nhập, quần lý dữ liệu trên Nền tầng hợp đồng lao động điện tử |",
             "Điều 14. Thu thập, cập nhật, quản lý dữ liệu trên Nền tảng hợp đồng lao động điện tử"),
        ]
        for old, new in replacements:
            text = text.replace(old, new)

    if doc_code == "145-2020-ND-CP":
        # Chuẩn hóa tên Chương bị OCR nhiễu dấu và sửa nhẹ điểm a) ở Điều 70
        chapter_fixes = [
            ("ĩ Chương I", "Chương I"),
            ("„ Chương H", "Chương II"),
            ("ChươngIH -", "Chương III"),
            ("Chương VII Ì", "Chương VII"),
            ("mm Chương VII", "Chương VIII"),
            ("Ĩ Chương TIX ì i ;", "Chương IX"),
            ("Ì „ Chương XI.", "Chương XI"),
        ]
        for old, new in chapter_fixes:
            text = text.replace(old, new)
        # Chương XII bị OCR thành lần xuất hiện thứ 2 của 'Chương XI.' (trước Điều 114)
        idx_114 = text.find("Điều 114.")
        if idx_114 != -1:
            idx_ch12 = text.rfind("Chương XI.", 0, idx_114)
            if idx_ch12 != -1:
                text = text[:idx_ch12] + "Chương XII" + text[idx_ch12 + len("Chương XI."):]
        text = text.replace("i mm Mục 2", "Mục 2")
        text = text.replace("\n. 8) Ít nhất 05 ngày làm việc", "\na) Ít nhất 05 ngày làm việc")
        text = text.replace(
            "\nmm Ít nhất bằng một phần tư thời hạn",
            "\nb) Ít nhất bằng một phần tư thời hạn",
        )
        text = text.replace(
            "Chương III\nHỢP ĐÔNG LAO ĐỘNG\nNỘI DUNG HỢP ĐỒNG LAO ĐỘNG",
            "Chương III\nHỢP ĐỒNG LAO ĐỘNG",
        )
        text = text.replace(
            "Điều 7. Thời hạn báo trước khi đơn phương chấm dứt hợp đồng lao động đôi với một sô ngành, nghệ, công việc đặc thù „ Ngành, nghề, công việc đặc thù",
            "Điều 7. Thời hạn báo trước khi đơn phương chấm dứt hợp đồng lao động đối với một số ngành, nghề, công việc đặc thù\nNgành, nghề, công việc đặc thù",
        )
        text = text.replace(
            "Điều 70. Trình tự, thủ tục xử lý kỹ luật lao động Trình tự, thủ tục xử lý kỷ luật lao động",
            "Điều 70. Trình tự, thủ tục xử lý kỷ luật lao động\nTrình tự, thủ tục xử lý kỷ luật lao động",
        )

    if doc_code == "158-2025-ND-CP":
        text = text.replace("Điều 39, Tính thời gian", "Điều 39. Tính thời gian", 1)

    if doc_code == "293-2025-ND-CP":
        text = text.replace(
            "Điều 5.HTiệu lực và tráchinhiệm thi hành",
            "Điều 5. Hiệu lực và trách nhiệm thi hành",
        )
        text = text.replace(
            "1. Nghị Đình này gỗ nh thi hành từ ngày 01 tháng 01 năm 2026.",
            "1. Nghị định này có hiệu lực thi hành từ ngày 01 tháng 01 năm 2026.",
        )
        text = text.replace(
            "2. Nghị điền số 74/2024/6Đ-CP ngày 30 tháng 6 năm 2024 của Chính phủ quy định mức lương tối thiều đối với người lao động làm việc theo hợp đồng lao động hết hiệu lực kế từ ngày Nghị định này có hiệu lực thi hành.",
            "2. Nghị định số 74/2024/NĐ-CP ngày 30 tháng 6 năm 2024 của Chính phủ quy định mức lương tối thiểu đối với người lao động làm việc theo hợp đồng lao động hết hiệu lực kể từ ngày Nghị định này có hiệu lực thi hành.",
        )
        # Chuẩn hóa bảng mức lương tối thiểu 4 vùng tại Khoản 1 Điều 3 (đối chiếu bản ký chính thức)
        text = re.sub(
            r"Mức lương tối thiểu tháng \| Mức lương tối thiểu giờ[\s\S]*?(?=\n2\. Danh mục địa bàn)",
            (
                "Vùng I: mức lương tối thiểu tháng là 5.310.000 đồng/tháng; mức lương tối thiểu giờ là 25.500 đồng/giờ.\n"
                "Vùng II: mức lương tối thiểu tháng là 4.730.000 đồng/tháng; mức lương tối thiểu giờ là 22.700 đồng/giờ.\n"
                "Vùng III: mức lương tối thiểu tháng là 4.140.000 đồng/tháng; mức lương tối thiểu giờ là 20.000 đồng/giờ.\n"
                "Vùng IV: mức lương tối thiểu tháng là 3.700.000 đồng/tháng; mức lương tối thiểu giờ là 17.800 đồng/giờ."
            ),
            text,
        )
        # Cắt bỏ Phụ lục danh sách xã/phường sau chữ ký Điều 5
        idx_cut = text.find("Các Bộ trưởng, Thủ tr")
        if idx_cut != -1:
            text = text[:idx_cut].rstrip()

    if doc_code == "74-2024-ND-CP":
        text = re.sub(
            r"Mức lương tôi thiểu tháng \| Mức lương tối thiểu giờ[\s\S]*?(?=\n2\. Danh mục địa)",
            (
                "Vùng I: mức lương tối thiểu tháng là 4.960.000 đồng/tháng; mức lương tối thiểu giờ là 23.800 đồng/giờ.\n"
                "Vùng II: mức lương tối thiểu tháng là 4.410.000 đồng/tháng; mức lương tối thiểu giờ là 21.200 đồng/giờ.\n"
                "Vùng III: mức lương tối thiểu tháng là 3.860.000 đồng/tháng; mức lương tối thiểu giờ là 18.600 đồng/giờ.\n"
                "Vùng IV: mức lương tối thiểu tháng là 3.450.000 đồng/tháng; mức lương tối thiểu giờ là 16.600 đồng/giờ."
            ),
            text,
        )
        idx_cut = text.find("Phụ lục\nDANH MỤC")
        if idx_cut == -1:
            idx_cut = text.find("PHỤ LỤC")
        if idx_cut != -1:
            text = text[:idx_cut].rstrip()

    return text


def _preprocess_lines(doc_code: str, raw_text: str) -> list[str]:
    """Chuẩn hóa dòng, gộp các dòng số khoản/điểm bị ngắt rời (VD '1.\\nNgười lao động\\nlà...')."""
    text = _clean_doc_specific_ocr(doc_code, raw_text)
    raw_lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    # Loại bỏ dòng trống và số trang scan nhiễu (VD: '! 7', '52 :', '89'),
    # nhưng GIỮ LẠI '1.', '2.' đơn lẻ để gộp với dòng thuật ngữ in nghiêng kế tiếp ở Điều Giải thích từ ngữ.
    raw_lines = [
        ln
        for ln in raw_lines
        if ln
        and (
            re.fullmatch(r"\d+[a-z]?\.", ln)
            or not re.fullmatch(r"[\W_]{0,4}\d{1,3}[\W_]{0,4}", ln)
        )
    ]
    raw_lines = _strip_footer(raw_lines)

    # Gộp trường hợp '1.' đứng 1 dòng riêng (do thẻ <i> trong HTML luật VN),
    # nhưng KHÔNG gộp số trang rác đứng trước Chương/Mục/Điều (VD: '28.\nĐiều 35.')
    heading_guard = re.compile(r"^(?:Chương|CHƯƠNG|Mục|MỤC|Điều)\s+")
    merged: list[str] = []
    i = 0
    while i < len(raw_lines):
        ln = raw_lines[i]
        if re.fullmatch(r"(?:\d+[a-z]?\.|[a-zđ]\))", ln) and i + 1 < len(raw_lines):
            nxt = raw_lines[i + 1]
            if heading_guard.match(nxt):
                # Số trang bị OCR dính dấu chấm đứng trước tiêu đề Chương/Mục/Điều -> bỏ qua
                i += 1
                continue
            combined = f"{ln} {nxt}"
            i += 2
            # Nếu dòng kế tiếp bắt đầu bằng chữ thường (VD 'là người từ đủ 15 tuổi...'), gộp tiếp
            while i < len(raw_lines) and raw_lines[i] and raw_lines[i][0].islower() and not re.match(r"^[a-zđ]\)\s", raw_lines[i]):
                combined += " " + raw_lines[i]
                i += 1
            merged.append(combined)
            continue
        merged.append(ln)
        i += 1
    return merged


def _assign_topic_tags(doc_code: str, art_num: str, text: str) -> list[str]:
    """Gắn nhãn chủ đề miền pháp luật lao động để hỗ trợ phân tích & đánh giá."""
    tags: list[str] = []
    num_match = re.match(r"(\d+)", art_num)
    num = int(num_match.group(1)) if num_match else 0
    low = text.lower()

    if doc_code == "45-2019-QH14":
        if 13 <= num <= 33:
            tags.append("labor_contract_general")
        if 24 <= num <= 27:
            tags.append("probation")
        if 34 <= num <= 48:
            tags.append("termination")
        if num == 35:
            tags.extend(["unilateral_employee", "notice_period", "waiver_exception"])
        if num == 36:
            tags.extend(["unilateral_employer", "notice_period"])
        if num == 37:
            tags.extend(["protected_exception", "unilateral_employer"])
        if num in (39, 40, 41):
            tags.append("illegal_termination")
        if num in (42, 43, 44):
            tags.append("restructuring")
        if num == 46:
            tags.append("severance_allowance")
        if num == 47:
            tags.append("job_loss_allowance")
        if num == 48:
            tags.append("termination_obligations")
        if 122 <= num <= 128:
            tags.append("disciplinary_dismissal")
        if 137 <= num <= 142:
            tags.extend(["maternity_protection", "protected_exception"])
        if num == 177:
            tags.extend(["union_protection", "protected_exception"])
    elif doc_code == "145-2020-ND-CP":
        if num == 7:
            tags.extend(["termination", "notice_period", "special_occupation"])
        if num == 8:
            tags.extend(["termination", "severance_allowance", "job_loss_allowance", "probation"])
        if num == 70:
            tags.append("disciplinary_dismissal")
    elif doc_code in ("38-2013-QH13", "74-2025-QH15"):
        if "bảo hiểm thất nghiệp" in low or "trợ cấp thất nghiệp" in low:
            tags.append("unemployment_benefit")
        if doc_code == "38-2013-QH13" and 42 <= num <= 56:
            tags.extend(["unemployment_benefit", "termination"])
        if doc_code == "74-2025-QH15" and 31 <= num <= 52:
            tags.extend(["unemployment_benefit", "termination"])
    elif doc_code == "337-2025-ND-CP":
        tags.append("electronic_contract")
        if num in (6, 7, 8, 9):
            tags.append("termination")
    elif doc_code == "10-2012-QH13":
        if 36 <= num <= 49:
            tags.append("termination")
        if num == 37:
            tags.extend(["unilateral_employee", "notice_period"])
        if num == 38:
            tags.extend(["unilateral_employer", "notice_period"])
        if num == 39:
            tags.append("protected_exception")
        if num in (41, 42, 43):
            tags.append("illegal_termination")
        if num in (44, 45, 48, 49):
            tags.extend(["restructuring", "severance_allowance", "job_loss_allowance"])
        if 123 <= num <= 127:
            tags.append("disciplinary_dismissal")
        if 155 <= num <= 157:
            tags.extend(["maternity_protection", "protected_exception"])

    # Deduplicate preserving order
    seen: set[str] = set()
    return [t for t in tags if not (t in seen or seen.add(t))]


def _parse_clauses_and_points(body_lines: list[str]) -> list[dict[str, Any]]:
    """Phân tách danh sách Khoản và Điểm từ phần thân của 1 Điều luật.

    Bỏ qua các số thứ tự nằm trong đoạn trích dẫn sửa đổi luật khác (`“1. ...”`),
    và bảo đảm số Khoản / nhãn Điểm tăng đơn điệu, không bao giờ trùng lặp.
    """
    clauses: list[dict[str, Any]] = []
    clause_re = re.compile(r"^(\d+[a-z]?)\.\s+(.+)$")
    point_re = re.compile(r"^([a-zđ])\)\s+(.+)$")

    current_clause: dict[str, Any] | None = None
    current_point: dict[str, Any] | None = None
    seen_clauses: set[str] = set()
    seen_points: set[str] = set()
    last_clause_int = 0
    in_quote = False

    def _opens_quote(line: str) -> bool:
        return bool(
            line.count("“") > line.count("”")
            and re.search(r"“(?:Điều\s+\d+|\d+[a-z]?\.|[a-zđ]\)|[A-ZÀ-Ỹ])", line)
            and not re.search(r"“\s*[-–—_\.]{1,4}", line)
        )

    for ln in body_lines:
        # Theo dõi trạng thái đang ở trong trích dẫn sửa đổi luật khác (“...”)
        if not in_quote:
            cm = clause_re.match(ln)
            if cm:
                cl_label = cm.group(1)
                cl_int = int(re.match(r"(\d+)", cl_label).group(1))
                is_suffix = not cl_label.isdigit()
                valid_progression = (
                    (current_clause is None and cl_int == 1 and not is_suffix)
                    or (
                        current_clause is not None
                        and not is_suffix
                        and last_clause_int < cl_int <= last_clause_int + 2
                    )
                    or (
                        current_clause is not None
                        and is_suffix
                        and cl_int == last_clause_int
                    )
                )
                if cl_label not in seen_clauses and valid_progression:
                    current_clause = {
                        "clause_number": cl_label,
                        "lines": [ln],
                        "points": [],
                    }
                    clauses.append(current_clause)
                    seen_clauses.add(cl_label)
                    seen_points = set()
                    current_point = None
                    last_clause_int = cl_int
                    # Cập nhật quote state sau khi tiêu thụ dòng này
                    in_quote = _opens_quote(ln)
                    continue

            pm = point_re.match(ln)
            if pm and current_clause is not None:
                pt_lbl = pm.group(1).lower()
                expected_rank = VN_POINT_RANK.get(pt_lbl, -1)
                prev_rank = (
                    VN_POINT_RANK.get(current_clause["points"][-1]["point_label"], -1)
                    if current_clause["points"]
                    else -1
                )
                if (
                    pt_lbl not in seen_points
                    and expected_rank != -1
                    and (
                        (not current_clause["points"] and expected_rank <= 2)
                        or (prev_rank < expected_rank <= prev_rank + 3)
                    )
                ):
                    current_point = {
                        "point_label": pt_lbl,
                        "lines": [ln],
                    }
                    current_clause["points"].append(current_point)
                    seen_points.add(pt_lbl)
                    current_clause["lines"].append(ln)
                    in_quote = _opens_quote(ln)
                    continue

        if current_point is not None:
            current_point["lines"].append(ln)
        if current_clause is not None:
            current_clause["lines"].append(ln)

        if _opens_quote(ln):
            in_quote = True
        elif ln.count("”") > ln.count("“"):
            in_quote = False

    return clauses


def _build_context_header(
    doc_title: str,
    doc_code: str,
    version_tag: str,
    effective_from: str,
    chapter: str | None,
    section: str | None,
    article_number: str,
    article_title: str | None,
    clause_number: str | None = None,
    point_label: str | None = None,
) -> str:
    parts = [f"{doc_title} ({doc_code}, {version_tag}, hiệu lực từ {effective_from})"]
    if chapter:
        parts.append(chapter)
    if section:
        parts.append(section)
    art_part = f"Điều {article_number}: {article_title}" if article_title else f"Điều {article_number}"
    parts.append(art_part)
    if clause_number is not None:
        parts.append(f"Khoản {clause_number}")
    if point_label is not None:
        parts.append(f"Điểm {point_label}")
    return " > ".join(parts)


def parse_statute_articles(doc_code: str, raw_text: str) -> list[dict[str, Any]]:
    """Trích xuất danh sách thô các Điều kèm Chương/Mục từ toàn văn 1 văn bản luật."""
    lines = _preprocess_lines(doc_code, raw_text)
    chapter_re = re.compile(r"^(?:Chương|CHƯƠNG)\s+([IVXLC]+)(?:[:\.\s]+(.*))?$")
    section_re = re.compile(r"^(?:Mục|MỤC)\s+(\d+)(?:[:\.\s]+(.*))?$")
    article_re = re.compile(r"^Điều\s+(\d+[a-z]?)[\.:]\s+(.+)$")

    current_chapter: str | None = None
    current_section: str | None = None
    articles: list[dict[str, Any]] = []
    cur_art: dict[str, Any] | None = None

    i = 0
    while i < len(lines):
        ln = lines[i]

        # 1. Chương mới
        chm = chapter_re.match(ln)
        if chm and len(ln) < 110 and not ln.endswith("."):
            roman = chm.group(1)
            rest = (chm.group(2) or "").strip()
            if not rest and i + 1 < len(lines) and not article_re.match(lines[i + 1]) and not section_re.match(lines[i + 1]):
                title_lines = [lines[i + 1]]
                i += 1
                # Một số tiêu đề Chương in hoa kéo dài 2 dòng trong PDF scan
                while (
                    i + 1 < len(lines)
                    and lines[i + 1].isupper()
                    and len(lines[i + 1]) > 3
                    and not article_re.match(lines[i + 1])
                    and not section_re.match(lines[i + 1])
                    and not chapter_re.match(lines[i + 1])
                ):
                    title_lines.append(lines[i + 1])
                    i += 1
                rest = " ".join(title_lines)
            current_chapter = f"Chương {roman}: {rest}" if rest else f"Chương {roman}"
            current_section = None
            i += 1
            continue

        # 2. Mục mới (loại trừ câu văn xuôi dài vô tình bắt đầu bằng 'Mục 2 Chương XIV của...')
        secm = section_re.match(ln)
        if secm and len(ln) < 95 and "của Bộ luật" not in ln and "theo quy định" not in ln:
            sec_num = secm.group(1)
            rest = (secm.group(2) or "").strip()
            if not rest and i + 1 < len(lines) and not article_re.match(lines[i + 1]):
                rest = lines[i + 1]
                i += 1
            current_section = f"Mục {sec_num}: {rest}" if rest else f"Mục {sec_num}"
            i += 1
            continue

        # 3. Điều mới
        artm = article_re.match(ln)
        if artm:
            art_num = artm.group(1)
            art_title = artm.group(2).strip()
            cur_art = {
                "article_number": art_num,
                "article_title": art_title,
                "chapter": current_chapter,
                "section": current_section,
                "body_lines": [],
            }
            articles.append(cur_art)
            i += 1
            continue

        if cur_art is not None:
            cur_art["body_lines"].append(ln)
        i += 1

    # Với BLLĐ 2012, sắp xếp chuẩn theo số Điều 1..242 và gắn đúng Chương/Mục
    if doc_code == "10-2012-QH13":
        articles.sort(key=lambda a: int(re.match(r"(\d+)", a["article_number"]).group(1)))
        for art in articles:
            n = int(re.match(r"(\d+)", art["article_number"]).group(1))
            for lo, hi, ch, sec in BLLD_2012_CHAPTER_RANGES:
                if lo <= n <= hi:
                    art["chapter"] = ch
                    art["section"] = sec
                    break

    return articles


def emit_units_for_article(
    art: dict[str, Any],
    *,
    doc_code: str,
    doc_title: str,
    doc_type: str,
    version_tag: str,
    issued_date: str,
    effective_from: str,
    effective_to: str | None,
    status: str,
    amending_doc_code: str | None,
    source_url: str,
) -> list[dict[str, Any]]:
    """Chuyển 1 Điều đã tách thành các bản ghi JSONL (Article + Clause + Point)."""
    art_num = art["article_number"]
    art_title = art["article_title"]
    chapter = art["chapter"]
    section = art["section"]
    body_lines: list[str] = art["body_lines"]

    full_text = f"Điều {art_num}. {art_title}"
    if body_lines:
        full_text += "\n" + "\n".join(body_lines)

    tags = _assign_topic_tags(doc_code, art_num, full_text)
    art_uid = make_unit_id(doc_code, version_tag, art_num)

    units: list[dict[str, Any]] = [
        {
            "unit_id": art_uid,
            "parent_unit_id": None,
            "doc_code": doc_code,
            "doc_title": doc_title,
            "doc_type": doc_type,
            "version_tag": version_tag,
            "hierarchy_level": "Article",
            "chapter": chapter,
            "section": section,
            "article_number": art_num,
            "article_title": art_title,
            "clause_number": None,
            "point_label": None,
            "text": full_text,
            "context_header": _build_context_header(
                doc_title, doc_code, version_tag, effective_from, chapter, section, art_num, art_title
            ),
            "issued_date": issued_date,
            "effective_from": effective_from,
            "effective_to": effective_to,
            "status": status,
            "amending_doc_code": amending_doc_code,
            "topic_tags": tags,
            "source_url": source_url,
        }
    ]

    clauses = _parse_clauses_and_points(body_lines)
    for cl in clauses:
        cl_num = cl["clause_number"]
        cl_text = "\n".join(cl["lines"]).strip()
        cl_uid = make_unit_id(doc_code, version_tag, art_num, cl_num)
        units.append(
            {
                "unit_id": cl_uid,
                "parent_unit_id": art_uid,
                "doc_code": doc_code,
                "doc_title": doc_title,
                "doc_type": doc_type,
                "version_tag": version_tag,
                "hierarchy_level": "Clause",
                "chapter": chapter,
                "section": section,
                "article_number": art_num,
                "article_title": art_title,
                "clause_number": cl_num,
                "point_label": None,
                "text": cl_text,
                "context_header": _build_context_header(
                    doc_title, doc_code, version_tag, effective_from, chapter, section, art_num, art_title, cl_num
                ),
                "issued_date": issued_date,
                "effective_from": effective_from,
                "effective_to": effective_to,
                "status": status,
                "amending_doc_code": amending_doc_code,
                "topic_tags": tags,
                "source_url": source_url,
            }
        )

        for pt in cl["points"]:
            pt_lbl = pt["point_label"]
            pt_text = "\n".join(pt["lines"]).strip()
            pt_uid = make_unit_id(doc_code, version_tag, art_num, cl_num, pt_lbl)
            units.append(
                {
                    "unit_id": pt_uid,
                    "parent_unit_id": cl_uid,
                    "doc_code": doc_code,
                    "doc_title": doc_title,
                    "doc_type": doc_type,
                    "version_tag": version_tag,
                    "hierarchy_level": "Point",
                    "chapter": chapter,
                    "section": section,
                    "article_number": art_num,
                    "article_title": art_title,
                    "clause_number": cl_num,
                    "point_label": pt_lbl,
                    "text": pt_text,
                    "context_header": _build_context_header(
                        doc_title, doc_code, version_tag, effective_from, chapter, section, art_num, art_title, cl_num, pt_lbl
                    ),
                    "issued_date": issued_date,
                    "effective_from": effective_from,
                    "effective_to": effective_to,
                    "status": status,
                    "amending_doc_code": amending_doc_code,
                    "topic_tags": tags,
                    "source_url": source_url,
                }
            )

    return units


def build_all_legal_units(raw_dir: Path = RAW_DIR) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Parse toàn bộ 6 văn bản gốc + 4 điều sửa đổi từ 18/VBHN-VPQH thành danh sách LegalUnit."""
    all_units: list[dict[str, Any]] = []
    stats: dict[str, Any] = {"by_doc": {}, "amended_versions_added": 0}

    # 1. Parse 6 văn bản nguồn chính
    for cfg in STATUTE_CONFIGS:
        path = raw_dir / cfg.filename
        if not path.exists():
            raise FileNotFoundError(f"Thiếu file văn bản gốc: {path}")
        articles = parse_statute_articles(cfg.doc_code, path.read_text(encoding="utf-8"))
        if len(articles) != cfg.expected_articles:
            raise ValueError(
                f"{cfg.doc_code}: kỳ vọng {cfg.expected_articles} Điều, nhưng parse được {len(articles)} Điều."
            )

        doc_units: list[dict[str, Any]] = []
        for art in articles:
            eff_to = cfg.effective_to
            status = cfg.status
            amend_code = cfg.amending_doc_code

            # Nếu là 1 trong 4 Điều bị sửa đổi của BLLĐ 2019 -> đóng mốc effective_to của bản v2021
            if cfg.doc_code == "45-2019-QH14" and art["article_number"] in BLLD_AMENDMENTS:
                info = BLLD_AMENDMENTS[art["article_number"]]
                eff_to = info["old_effective_to"]
                status = "amended"
                amend_code = info["amending_doc_code"]

            doc_units.extend(
                emit_units_for_article(
                    art,
                    doc_code=cfg.doc_code,
                    doc_title=cfg.doc_title,
                    doc_type=cfg.doc_type,
                    version_tag=cfg.version_tag,
                    issued_date=cfg.issued_date,
                    effective_from=cfg.effective_from,
                    effective_to=eff_to,
                    status=status,
                    amending_doc_code=amend_code,
                    source_url=cfg.source_url,
                )
            )

        all_units.extend(doc_units)
        stats["by_doc"][cfg.doc_code] = {
            "articles": len(articles),
            "clauses": sum(1 for u in doc_units if u["hierarchy_level"] == "Clause"),
            "points": sum(1 for u in doc_units if u["hierarchy_level"] == "Point"),
            "total_units": len(doc_units),
        }

    # 2. Thêm các phiên bản sửa đổi 2026 từ 18-VBHN-VPQH.txt (KHÔNG ghi đè v2021!)
    vbhn_path = raw_dir / "18-VBHN-VPQH.txt"
    vbhn_articles = {
        a["article_number"]: a
        for a in parse_statute_articles("18-VBHN-VPQH", vbhn_path.read_text(encoding="utf-8"))
    }
    added_amend_units: list[dict[str, Any]] = []
    for art_num, info in BLLD_AMENDMENTS.items():
        art = vbhn_articles[art_num]
        added_amend_units.extend(
            emit_units_for_article(
                art,
                doc_code="45-2019-QH14",
                doc_title="Bộ luật Lao động 2019 (hợp nhất 18/VBHN-VPQH)",
                doc_type="Code",
                version_tag=info["new_version_tag"],
                issued_date=info["new_issued_date"],
                effective_from=info["new_effective_from"],
                effective_to=None,
                status="active",
                amending_doc_code=info["amending_doc_code"],
                source_url=info["source_url"],
            )
        )

    all_units.extend(added_amend_units)
    stats["amended_versions_added"] = len(added_amend_units)

    # Kiểm tra trùng unit_id tuyệt đối
    seen_ids: set[str] = set()
    dups: list[str] = []
    for u in all_units:
        if u["unit_id"] in seen_ids:
            dups.append(u["unit_id"])
        seen_ids.add(u["unit_id"])
    if dups:
        raise ValueError(f"Phát hiện unit_id trùng lặp: {dups[:10]}")

    stats["total_units"] = len(all_units)
    return all_units, stats


def write_legal_units_jsonl(units: list[dict[str, Any]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
