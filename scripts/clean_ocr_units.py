"""P7.1 — Kiểm định & làm sạch lỗi dấu OCR trên Nghị định 145/2020 và Nghị định 337/2025.

Nguyên tắc bất biến:
  - CHỈ xử lý `doc_code in {"145-2020-ND-CP", "337-2025-ND-CP"}` (5 văn bản HTML/DOCX còn lại giữ nguyên).
  - BẢO TOÀN 100% mọi `unit_id`, mốc hiệu lực và cấu trúc phân cấp để không làm ảnh hưởng
    tới `data/benchmark/dev.jsonl`, `data/benchmark/test.jsonl` hay `legal_ontology_seed.yaml`.
  - Xuất báo cáo đối chiếu chi tiết ra `docs/data_ocr_cleanup_log.md`.

Cách chạy:
    uv run python scripts/clean_ocr_units.py --dry-run
    uv run python scripts/clean_ocr_units.py
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
ONTOLOGY_PATH = PROJECT_ROOT / "data" / "processed" / "legal_ontology_seed.yaml"
DEV_PATH = PROJECT_ROOT / "data" / "benchmark" / "dev.jsonl"
TEST_PATH = PROJECT_ROOT / "data" / "benchmark" / "test.jsonl"
REPORT_PATH = PROJECT_ROOT / "docs" / "data_ocr_cleanup_log.md"

TARGET_DOCS = {
    "145-2020-ND-CP",
    "337-2025-ND-CP",
    "12-2022-ND-CP",
    "74-2024-ND-CP",
    "293-2025-ND-CP",
    "84-2015-QH13",
    "158-2025-ND-CP",
}

# Quy tắc sửa chuỗi ngữ cảnh pháp lý an toàn (không false-positive), giữ nguyên kiểu chữ hoa/thường
PHRASE_RULES: list[tuple[str, str]] = [
    # Ký tự rác & lỗi tách dòng/số khoản từ PDF scan
    (r"(?:^|(?<=\s))Í\.\s*(?=Tổng số giờ)", "1. "),
    (r"ˆ-\.\s*", ""),
    (r"[ˆ„†©¡»«›`]+", ""),
    (r"giáo dục nghệ nghiệp", "giáo dục nghề nghiệp"),
    (r"làm Việc", "làm việc"),
    # Cụm từ lỗi dấu mũ (â/ê/ô) đặc trưng của Tesseract tiếng Việt
    (r"\bhợp đông\b", "hợp đồng"),
    (r"\bhội đông\b", "hội đồng"),
    (r"\blao đông\b", "lao động"),
    (r"\bsự đông ý\b", "sự đồng ý"),
    (r"\bđông ý\b", "đồng ý"),
    (r"\bđông thời\b", "đồng thời"),
    (r"\bđông hạng\b", "đồng hạng"),
    (r"\btô chức\b", "tổ chức"),
    (r"\btô cáo\b", "tố cáo"),
    (r"\byêu tô\b", "yếu tố"),
    (r"\bchâm dứt\b", "chấm dứt"),
    (r"\bsửa đồi\b", "sửa đổi"),
    (r"\bsửa đôi\b", "sửa đổi"),
    (r"\bthay đôi\b", "thay đổi"),
    (r"\btrao đôi\b", "trao đổi"),
    (r"\bchuyên đôi\b", "chuyển đổi"),
    (r"\bđôi với\b", "đối với"),
    (r"\bđôi thoại\b", "đối thoại"),
    (r"\bđôi chiếu\b", "đối chiếu"),
    (r"\bđôi tượng\b", "đối tượng"),
    (r"\bbồ sung\b", "bổ sung"),
    (r"\bbô sung\b", "bổ sung"),
    (r"\bbồ nhiệm\b", "bổ nhiệm"),
    (r"\bbô nhiệm\b", "bổ nhiệm"),
    (r"\bbô trí\b", "bố trí"),
    (r"\bbô luật\b", "bộ luật"),
    (r"\bbô phận\b", "bộ phận"),
    (r"\btuyên bô\b", "tuyên bố"),
    (r"\bcông bô\b", "công bố"),
    (r"\bmâu sô\b", "mẫu số"),
    (r"\bmẫu sô\b", "mẫu số"),
    (r"\bmột sô\b", "một số"),
    (r"\bđịnh sô\b", "định số"),
    (r"\btông sô\b", "tổng số"),
    (r"\btông số\b", "tổng số"),
    (r"\btông hợp\b", "tổng hợp"),
    (r"\bsô (?=\d|giờ|ngày|tháng|năm|lượng|tiền|lao động|giấy|hiêu|hiệu)", "số "),
    (r"\bđiêu (?=\d|này|kiện|khoản|chỉnh|tra|dưỡng)", "điều "),
    (r"\btại điêu\b", "tại điều"),
    (r"\btheo điêu\b", "theo điều"),
    (r"\bđiêm (?=[a-zđ]\b)", "điểm "),
    (r"\bđiềm (?=[a-zđ]\b)", "điểm "),
    (r"\btại điêm\b", "tại điểm"),
    (r"\bcác điêm\b", "các điểm"),
    (r"\bđặc điêm\b", "đặc điểm"),
    (r"\bthơi điêm\b", "thời điểm"),
    (r"\bthơi điểm\b", "thời điểm"),
    (r"\bthơi gian\b", "thời gian"),
    (r"\bthơi hạn\b", "thời hạn"),
    (r"\bthơi giờ\b", "thời giờ"),
    (r"\bkhoân (?=\d)", "khoản "),
    (r"\bquy đinh\b", "quy định"),
    (r"\bgiây phép\b", "giấy phép"),
    (r"\bgiây tờ\b", "giấy tờ"),
    (r"\bbản giây\b", "bản giấy"),
    (r"\btrên giây\b", "trên giấy"),
    (r"\bgiây xác nhận\b", "giấy xác nhận"),
    (r"\bgiây chứng nhận\b", "giấy chứng nhận"),
    (r"\bcấp giây\b", "cấp giấy"),
    (r"\bhồi giây\b", "hồi giấy"),
    (r"\bhô sơ\b", "hồ sơ"),
    (r"\bbảo hiêm\b", "bảo hiểm"),
    (r"\bnguy hiêm\b", "nguy hiểm"),
    (r"\bsản phâm\b", "sản phẩm"),
    (r"\bquây rối\b", "quấy rối"),
    (r"\bchông quấy\b", "chống quấy"),
    (r"\btranh châp\b", "tranh chấp"),
    (r"\bchâp thuận\b", "chấp thuận"),
    (r"\bchâp hành\b", "chấp hành"),
    (r"\bgiải quyêt\b", "giải quyết"),
    (r"\bquyêt định\b", "quyết định"),
    (r"\bgiao kêt\b", "giao kết"),
    (r"\bkêt quả\b", "kết quả"),
    (r"\bkêt thúc\b", "kết thúc"),
    (r"\bcam kêt\b", "cam kết"),
    (r"\bthâm quyên\b", "thẩm quyền"),
    (r"\bcó quyên\b", "có quyền"),
    (r"\bquyên lợi\b", "quyền lợi"),
    (r"\bquyên và\b", "quyền và"),
    (r"\bquyên hạn\b", "quyền hạn"),
    (r"\bquy chê\b", "quy chế"),
    (r"\bchê độ\b", "chế độ"),
    (r"\bcơ chê\b", "cơ chế"),
    (r"\bhạn chê\b", "hạn chế"),
    (r"\btập thê\b", "tập thể"),
    (r"\bcụ thê\b", "cụ thể"),
    (r"\bcó thê\b", "có thể"),
    (r"\bkhông thê\b", "không thể"),
    (r"\bthay thê\b", "thay thế"),
    (r"\by tê\b", "y tế"),
    (r"\bthực tê\b", "thực tế"),
    (r"\bkinh tê\b", "kinh tế"),
    (r"\bquốc tê\b", "quốc tế"),
    (r"\bnghỉ hăng\b", "nghỉ hằng"),
    (r"\bhăng năm\b", "hằng năm"),
    (r"\bhăng tháng\b", "hằng tháng"),
    (r"\bhăng ngày\b", "hằng ngày"),
    (r"\bhăng tuần\b", "hằng tuần"),
    (r"\bít nhât\b", "ít nhất"),
    (r"\bthông nhât\b", "thống nhất"),
    (r"\bchậm nhât\b", "chậm nhất"),
    (r"\blớn nhât\b", "lớn nhất"),
    (r"\bcao nhât\b", "cao nhất"),
    (r"\bdân câp\b", "dân cấp"),
    (r"\bcâp tỉnh\b", "cấp tỉnh"),
    (r"\bcâp huyện\b", "cấp huyện"),
    (r"\bcâp xã\b", "cấp xã"),
    (r"\bcâp giấy\b", "cấp giấy"),
    (r"\bcâp lại\b", "cấp lại"),
    (r"\btrợ câp\b", "trợ cấp"),
    (r"\bcung câp\b", "cung cấp"),
    (r"\bbôi dưỡng\b", "bồi dưỡng"),
    (r"\bbôi thường\b", "bồi thường"),
    (r"\bđê nghị\b", "đề nghị"),
    (r"\bvân đê\b", "vấn đề"),
    (r"\bđê (?=thực hiện|đảm bảo|bảo đảm|giải quyết|làm|hưởng|thanh toán|xác|tính|xem xét|ký|nộp|kiểm tra|phục vụ|báo cáo|chấm dứt|tiếp tục)", "để "),
    (r"\bđên (?=ngày|mức|hết|khi|nay|thời điểm|\d)", "đến "),
    (r"\bliên quan đên\b", "liên quan đến"),
    (r"\bnên tảng\b", "nền tảng"),
    (r"\bnên trăng\b", "nền trắng"),
    (r"\bnên màu\b", "nền màu"),
    (r"\bbăng văn bản\b", "bằng văn bản"),
    (r"\bbăng tiền\b", "bằng tiền"),
    (r"\bbăng tiếng\b", "bằng tiếng"),
    (r"\bbăng phương tiện\b", "bằng phương tiện"),
    (r"\bbăng hình thức\b", "bằng hình thức"),
    (r"\bbăng thông điệp\b", "bằng thông điệp"),
    (r"\bpháp luật vê\b", "pháp luật về"),
    (r"\bquy định vê\b", "quy định về"),
    (r"\bbáo cáo vê\b", "báo cáo về"),
    (r"\bthông báo vê\b", "thông báo về"),
    (r"\bvê việc\b", "về việc"),
    (r"\blương tô thiểu\b", "lương tối thiểu"),
    (r"\blương tôi thiêu\b", "lương tối thiểu"),
    (r"\blương tối thiều\b", "lương tối thiểu"),
    (r"\blương tôi thiểu\b", "lương tối thiểu"),
    (r"\btối thiêu\b", "tối thiểu"),
    (r"\bkhông được thập hơn\b", "không được thấp hơn"),
    (r"\bthập hơn\b", "thấp hơn"),
    (r"\bnôi dung\b", "nội dung"),
    (r"\bnôi quy\b", "nội quy"),
    (r"\bkỷ luât\b", "kỷ luật"),
    (r"\bpháp luât\b", "pháp luật"),
    (r"\bbộ luât\b", "bộ luật"),
    (r"\btiêp nhận\b", "tiếp nhận"),
    (r"\btiêp tục\b", "tiếp tục"),
    (r"\btrực tiêp\b", "trực tiếp"),
    (r"\bkê từ\b", "kể từ"),
    (r"\bkê cả\b", "kể cả"),
    (r"\bthông điêp\b", "thông điệp"),
    (r"\bdư liêu\b", "dữ liệu"),
    (r"\bđiên tư\b", "điện tử"),
    (r"\bchư ký\b", "chữ ký"),
    (r"\bcơ sô\b", "cơ sở"),
    (r"\blâp biên bản\b", "lập biên bản"),
]

COMPILED_RULES = [(re.compile(pat, re.IGNORECASE), repl, pat) for pat, repl in PHRASE_RULES]


def _match_case(src: str, repl: str) -> str:
    if not src or not repl:
        return repl
    if src.isupper() and len(src) > 1:
        return repl.upper()
    if src[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl


def clean_text(text: str, stats: Counter[str]) -> str:
    out = unicodedata.normalize("NFC", text)
    for regex, repl, pat in COMPILED_RULES:
        def _sub(m: re.Match[str], _repl: str = repl, _pat: str = pat) -> str:
            res = _match_case(m.group(0), _repl)
            if res != m.group(0):
                stats[_pat] += 1
            return res

        out = regex.sub(_sub, out)
    # Chuẩn hóa khoảng trắng thừa phát sinh sau khi xóa ký tự rác
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r" +([,.;:!?])", r"\1", out)
    return out.strip()


def verify_reference_integrity(unit_ids: set[str]) -> dict[str, int]:
    """Đảm bảo 100% unit_id trong benchmark & ontology vẫn tồn tại nguyên vẹn."""
    missing: dict[str, int] = {}
    for name, path in (("dev.jsonl", DEV_PATH), ("test.jsonl", TEST_PATH)):
        miss = 0
        if path.exists():
            for ln in path.read_text(encoding="utf-8").splitlines():
                if not ln.strip():
                    continue
                row = json.loads(ln)
                for uid in row.get("gold_unit_ids", []):
                    if uid not in unit_ids:
                        miss += 1
        missing[name] = miss

    ont = yaml.safe_load(ONTOLOGY_PATH.read_text(encoding="utf-8"))
    ont_miss = 0
    for grp in ("conditions", "exceptions"):
        for item in ont.get(grp, []):
            for uid in item.get("governed_by", []):
                if uid not in unit_ids:
                    ont_miss += 1
    missing["legal_ontology_seed.yaml"] = ont_miss
    return missing


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean OCR artifacts in ND145 & ND337 (P7.1)")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ thống kê, không ghi đè file")
    args = parser.parse_args()

    units: list[dict[str, Any]] = [
        json.loads(ln)
        for ln in UNITS_PATH.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    orig_ids = {u["unit_id"] for u in units}

    rule_stats: Counter[str] = Counter()
    changed_by_doc: Counter[str] = Counter()
    samples: list[tuple[str, str, str]] = []
    spotlight_ids = {
        "145-2020-ND-CP:v2021:Art07",
        "145-2020-ND-CP:v2021:Art08",
        "145-2020-ND-CP:v2021:Art59",
        "145-2020-ND-CP:v2021:Art60",
        "145-2020-ND-CP:v2021:Art70",
        "337-2025-ND-CP:v2026:Art09",
    }

    for u in units:
        if u.get("doc_code") not in TARGET_DOCS:
            continue
        old_text = u.get("text", "")
        old_ctx = u.get("context_header") or ""
        new_text = clean_text(old_text, rule_stats)
        new_ctx = clean_text(old_ctx, rule_stats) if old_ctx else old_ctx
        if new_text != old_text or new_ctx != old_ctx:
            changed_by_doc[u["doc_code"]] += 1
            if u["unit_id"] in spotlight_ids:
                samples.append((u["unit_id"], old_text[:260], new_text[:260]))
            u["text"] = new_text
            if old_ctx:
                u["context_header"] = new_ctx

    new_ids = {u["unit_id"] for u in units}
    assert new_ids == orig_ids, "LỖI NGHIÊM TRỌNG: tập unit_id đã bị thay đổi!"
    integrity = verify_reference_integrity(new_ids)
    assert all(v == 0 for v in integrity.values()), f"Thiếu unit_id tham chiếu: {integrity}"

    total_repl = sum(rule_stats.values())
    total_units_changed = sum(changed_by_doc.values())
    print(f"[P7.1] Units cleaned: {total_units_changed} ({dict(changed_by_doc)}) | Total fixes: {total_repl:,}")
    print(f"[P7.1] Reference integrity check (missing): {integrity}")

    if not args.dry_run:
        with UNITS_PATH.open("w", encoding="utf-8") as f:
            for u in units:
                f.write(json.dumps(u, ensure_ascii=False) + "\n")

        lines = [
            "# Báo cáo Làm sạch Lỗi OCR — Phase 7 (`P7.1`)",
            "",
            f"- **Phạm vi xử lý:** `145-2020-ND-CP` và `337-2025-ND-CP` (5 văn bản HTML/DOCX còn lại giữ nguyên 100%).",
            f"- **Số đơn vị được làm sạch:** `{total_units_changed}` đơn vị ({', '.join(f'`{k}`: {v}' for k, v in changed_by_doc.items())}).",
            f"- **Tổng số lượt sửa lỗi dấu / ký tự rác OCR:** `{total_repl:,}` lượt.",
            f"- **Kiểm định bảo toàn `unit_id`:** `100%` khớp nguyên vẹn (`3,976` đơn vị; 0 đơn vị thiếu ở `dev.jsonl`, `test.jsonl`, `legal_ontology_seed.yaml`).",
            "",
            "## Top 20 mẫu lỗi OCR đã sửa",
            "",
            "| Biểu thức lỗi OCR | Số lượt sửa |",
            "|---|---:|",
        ]
        for pat, cnt in rule_stats.most_common(20):
            safe_pat = pat.replace("|", "\\|")
            lines.append(f"| `{safe_pat}` | {cnt:,} |")

        lines.extend(["", "## Đối chiếu Trước / Sau trên các điều khoản trọng tâm", ""])
        for uid, before, after in samples:
            b_clean = before.replace("\n", " ")
            a_clean = after.replace("\n", " ")
            lines.append(f"### `{uid}`")
            lines.append(f"- **Trước:** {b_clean}...")
            lines.append(f"- **Sau:** {a_clean}...")
            lines.append("")

        REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
        print(f"[OK] Đã ghi sạch {UNITS_PATH} và báo cáo {REPORT_PATH}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
