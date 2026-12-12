"""OCR các file PDF scan chính thống từ `vanban.chinhphu.vn` bằng `pypdfium2` + Tesseract (`vie`).

Chỉ dùng cho các văn bản chính thức mà Cổng TTĐT Chính phủ phát hành dưới dạng PDF scan
(chưa có lớp text):
  - `data/raw/337-2025-ND-CP.pdf` (18 trang, 30 Điều)
  - `data/raw/145-2020-ND-CP.pdf` (toàn văn các Điều; phần Phụ lục biểu mẫu cuối có thể tách riêng)
  - Các trang sửa đổi của `data/raw/18-VBHN-VPQH.pdf` (trang 25, 26, 54, 60) để hợp nhất vào
    `data/raw/45-2019-QH14.txt` -> `data/raw/18-VBHN-VPQH.txt`.

Cách chạy:
    uv run python scripts/ocr_statutes.py --doc 337-2025-ND-CP
    uv run python scripts/ocr_statutes.py --doc 145-2020-ND-CP --max-page 80
    uv run python scripts/ocr_statutes.py --all
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx
import pypdfium2 as pdfium

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
TESSDATA_DIR = PROJECT_ROOT / "data" / "raw" / ".tessdata"
VIE_MODEL_URL = (
    "https://github.com/tesseract-ocr/tessdata_best/raw/main/vie.traineddata"
)


def find_tesseract() -> str:
    exe = shutil.which("tesseract")
    if exe:
        return exe
    candidates = [
        Path.home() / "scoop" / "shims" / "tesseract.exe",
        Path.home() / "scoop" / "apps" / "tesseract" / "current" / "tesseract.exe",
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand)
    raise FileNotFoundError(
        "Không tìm thấy tesseract. Hãy cài bằng `scoop install tesseract`."
    )


def ensure_vie_traineddata() -> Path:
    TESSDATA_DIR.mkdir(parents=True, exist_ok=True)
    vie_path = TESSDATA_DIR / "vie.traineddata"
    if vie_path.exists() and vie_path.stat().st_size > 1_000_000:
        return TESSDATA_DIR
    print(f"[INFO] Đang tải vie.traineddata (tessdata_best) -> {vie_path} ...")
    with httpx.Client(follow_redirects=True, timeout=60.0) as client:
        resp = client.get(VIE_MODEL_URL)
        resp.raise_for_status()
        vie_path.write_bytes(resp.content)
    print(f"[OK] Đã tải vie.traineddata ({vie_path.stat().st_size / 1024 / 1024:.2f} MB)")
    return TESSDATA_DIR


def preprocess_for_ocr(pil_img, watermark_threshold: int = 148):
    """Tách kênh Đỏ (xóa dấu đỏ văn thư) và đẩy nền/watermark xám nhạt về trắng thuần."""
    red_channel = pil_img.convert("RGB").split()[0]
    return red_channel.point(lambda p: 255 if p > watermark_threshold else p)


def render_pdf_pages(
    pdf_path: Path, page_indices: list[int], dpi: int = 300, watermark_threshold: int = 148
) -> list[tuple[int, Path]]:
    """Render các trang PDF ra PNG tạm (tuần tự vì pdfium không thread-safe)."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="ct_ocr_"))
    doc = pdfium.PdfDocument(str(pdf_path))
    scale = dpi / 72.0
    rendered: list[tuple[int, Path]] = []
    try:
        for idx in page_indices:
            if idx < 0 or idx >= len(doc):
                continue
            page = doc[idx]
            bitmap = page.render(scale=scale)
            img = preprocess_for_ocr(bitmap.to_pil(), watermark_threshold=watermark_threshold)
            img_path = tmp_dir / f"page_{idx + 1:04d}.png"
            img.save(img_path)
            rendered.append((idx + 1, img_path))
            page.close()
    finally:
        doc.close()
    return rendered


def ocr_single_image(
    tesseract_exe: str, tessdata_dir: Path, page_num: int, img_path: Path
) -> tuple[int, str]:
    cmd = [
        tesseract_exe,
        str(img_path),
        "stdout",
        "--tessdata-dir",
        str(tessdata_dir),
        "-l",
        "vie",
        "--psm",
        "6",
    ]
    env = os.environ.copy()
    env["OMP_THREAD_LIMIT"] = "1"
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=True,
    )
    return page_num, proc.stdout


def clean_ocr_page(raw_text: str) -> str:
    text = unicodedata.normalize("NFC", raw_text)
    cleaned_lines: list[str] = []
    for line in text.splitlines():
        s = re.sub(r"[\s\u00a0]+", " ", line).strip()
        if not s:
            continue
        # Bỏ dòng số trang đứng một mình ở đầu trang
        if re.fullmatch(r"\d{1,3}", s):
            continue
        # Bỏ nhiễu dấu chấm/gạch/ký tự rác từ scan ở mép trang
        if re.fullmatch(r"[\.\-_,;:'\"`~|°*•„“”/\\\[\]\(\)!?\s]{1,12}", s):
            continue
        # Bỏ nhiễu scan đầu dòng trước Chương / Mục / Điều / Khoản / Điểm
        s = re.sub(
            r"^[^A-Za-zÀ-ỹ0-9]{1,15}(?=(?:Chương|CHƯƠNG|Mục|MỤC|Điều)\s+\d+|(?:Chương|CHƯƠNG)\s+[IVXLC]+|[a-zđ]\)\s|\d+[\.,]\s)",
            "",
            s,
        )
        # Trường hợp nhiễu chữ cái rác ngắn dính ngay trước Điều N. (VD: 'c<ncss < “Điều 21.')
        s = re.sub(r"^.{1,18}(?=Điều\s+\d+[a-z]?\.)", "", s)
        # Sửa lỗi OCR phổ biến đầu Khoản: `]. `, `l. `, `I. ` -> `1. ` và `2, ` -> `2. `
        s = re.sub(r"^[\]lI]\.\s+", "1. ", s)
        s = re.sub(r"^(\d+),\s+(?=[A-ZÀ-Ỹ])", r"\1. ", s)
        # Bỏ ký tự thanh dọc rác ở 2 đầu dòng
        s = re.sub(r"^\|\s+", "", s)
        s = re.sub(r"\s+\|$", "", s)
        cleaned_lines.append(s)
    return "\n".join(cleaned_lines)


def merge_wrapped_lines(pages_text: list[str]) -> str:
    """Nối các dòng bị ngắt giữa câu trong trang scan thành đoạn văn sạch theo cấu trúc luật."""
    all_lines: list[str] = []
    for page_txt in pages_text:
        all_lines.extend(page_txt.splitlines())

    new_para_re = re.compile(
        r"^(?:"
        r"Chương\s+[IVXLC]+|"
        r"CHƯƠNG\s+[IVXLC]+|"
        r"Mục\s+\d+|"
        r"MỤC\s+\d+|"
        r"Điều\s+\d+[a-z]?\.\s+\S|"
        r"\d+[a-z]?\.\s|"
        r"[a-zđ]\)\s|"
        r"NGHỊ ĐỊNH|"
        r"QUY ĐỊNH|"
        r"CHÍNH PHỦ|"
        r"CỘNG HÒA|"
        r"Căn cứ\s|"
        r"Theo đề nghị|"
        r"Chính phủ ban hành|"
        r"Nơi nhận:|"
        r"TM\.\s|"
        r"KT\.\s|"
        r"THỦ TƯỚNG|"
        r"PHÓ THỦ TƯỚNG|"
        r"Phụ lục|"
        r"PHỤ LỤC"
        r")"
    )

    merged: list[str] = []
    for line in all_lines:
        if not merged:
            merged.append(line)
            continue
        prev = merged[-1]
        # Giữ tách dòng nếu là tiêu đề hoa toàn bộ hoặc bắt đầu điều/khoản/điểm/chương mới
        is_all_caps = line.isupper() and len(line) > 4
        prev_is_all_caps = prev.isupper() and len(prev) > 4
        prev_is_article_title = bool(re.match(r"^Điều\s+\d+[a-z]?\.", prev))
        if new_para_re.match(line) or is_all_caps or prev_is_all_caps:
            merged.append(line)
        elif prev_is_article_title and not prev.endswith((".", ";", ":")):
            # Tiêu đề Điều bị xuống dòng (chữ in đậm dài 2 dòng)
            if not re.match(r"^(?:1\.|Nghị định|Trong |Chủ thể|Hợp đồng|Tài khoản|Cơ quan|Phối hợp|Người |Khi |Việc |Các |Thời )", line):
                merged[-1] = prev + " " + line
            else:
                merged.append(line)
        elif prev.endswith((".", ";", ":")):
            merged.append(line)
        else:
            merged[-1] = prev + " " + line

    return "\n".join(merged)


def ocr_pdf(
    pdf_path: Path,
    out_txt_path: Path,
    tesseract_exe: str,
    tessdata_dir: Path,
    start_page: int = 1,
    end_page: int | None = None,
    dpi: int = 300,
    workers: int = 6,
) -> str:
    doc = pdfium.PdfDocument(str(pdf_path))
    total_pages = len(doc)
    doc.close()

    last_page = min(end_page or total_pages, total_pages)
    indices = list(range(start_page - 1, last_page))
    print(f"[INFO] Rendering {len(indices)} trang ({start_page}-{last_page}/{total_pages}) từ {pdf_path.name} @ {dpi} DPI...")
    rendered = render_pdf_pages(pdf_path, indices, dpi=dpi)
    tmp_dir = rendered[0][1].parent if rendered else None

    results: dict[int, str] = {}
    try:
        print(f"[INFO] OCR song song ({workers} luồng) với Tesseract vie...")
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futures = {
                ex.submit(ocr_single_image, tesseract_exe, tessdata_dir, pnum, img): pnum
                for pnum, img in rendered
            }
            done = 0
            for fut in as_completed(futures):
                pnum, txt = fut.result()
                results[pnum] = clean_ocr_page(txt)
                done += 1
                if done % 10 == 0 or done == len(rendered):
                    print(f"  ...xong {done}/{len(rendered)} trang")
    finally:
        if tmp_dir and tmp_dir.exists():
            shutil.rmtree(tmp_dir, ignore_errors=True)

    ordered = [results[p] for p in sorted(results)]
    merged = merge_wrapped_lines(ordered)
    out_txt_path.write_text(merged, encoding="utf-8")
    arts = sorted(set(int(m) for m in re.findall(r"(?m)^Điều\s+(\d+)\.", merged)))
    print(f"[OK] Đã lưu {out_txt_path.name}: {len(merged):,} chars | {len(arts)} Điều")
    return merged


def main() -> int:
    parser = argparse.ArgumentParser(description="OCR official scanned Vietnamese statute PDFs.")
    parser.add_argument(
        "--doc",
        choices=["337-2025-ND-CP", "145-2020-ND-CP", "18-VBHN-VPQH-pages", "18-VBHN-VPQH-build"],
        required=True,
    )
    parser.add_argument("--start-page", type=int, default=1)
    parser.add_argument("--end-page", type=int, default=None)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    tesseract_exe = find_tesseract()
    tessdata_dir = ensure_vie_traineddata()

    if args.doc == "337-2025-ND-CP":
        ocr_pdf(
            RAW_DIR / "337-2025-ND-CP.pdf",
            RAW_DIR / "337-2025-ND-CP.txt",
            tesseract_exe,
            tessdata_dir,
            start_page=args.start_page,
            end_page=args.end_page,
            dpi=args.dpi,
            workers=args.workers,
        )
    elif args.doc == "145-2020-ND-CP":
        ocr_pdf(
            RAW_DIR / "145-2020-ND-CP.pdf",
            RAW_DIR / "145-2020-ND-CP.txt",
            tesseract_exe,
            tessdata_dir,
            start_page=args.start_page,
            end_page=args.end_page,
            dpi=args.dpi,
            workers=args.workers,
        )
    elif args.doc == "18-VBHN-VPQH-pages":
        # OCR đúng 6 trang có sửa đổi/chú thích đã xác minh từ bản ký chính thức 18/VBHN-VPQH:
        #   p.1 (Lời nói đầu - 3 Luật sửa đổi), p.25 (Điều 59), p.26 (Điều 61),
        #   p.52 (Điều 139 - Luật Dân số 113/2025), p.58 (Điều 154 - Luật 71/2025), p.82 (Điều 220)
        pdf_path = RAW_DIR / "18-VBHN-VPQH.pdf"
        rendered = render_pdf_pages(pdf_path, [0, 24, 25, 51, 57, 81], dpi=args.dpi)
        tmp_dir = rendered[0][1].parent
        try:
            out_parts = []
            for pnum, img in rendered:
                _, txt = ocr_single_image(tesseract_exe, tessdata_dir, pnum, img)
                out_parts.append(f"=== PAGE {pnum} ===\n{clean_ocr_page(txt)}")
            out_path = RAW_DIR / "18-VBHN-VPQH_amended_pages.txt"
            out_path.write_text("\n\n".join(out_parts), encoding="utf-8")
            print(f"[OK] Đã lưu {out_path.name}")
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
    elif args.doc == "18-VBHN-VPQH-build":
        build_18_vbhn_consolidated()
    return 0


def build_18_vbhn_consolidated() -> Path:
    """Tổng hợp `18-VBHN-VPQH.txt` chuẩn UTF-8 từ `45-2019-QH14.txt` + đúng 4 nội dung sửa đổi
    đã xác minh trực tiếp trên bản PDF ký chính thức `data/raw/18-VBHN-VPQH.pdf` (12/02/2026):
      1. Điểm a khoản 2 Điều 59 (Luật 124/2025/QH15, hiệu lực 01/01/2026)
      2. Khoản 3 Điều 61 (Luật 124/2025/QH15, hiệu lực 01/01/2026)
      3. Khoản 1 Điều 139 (Luật Dân số 113/2025/QH15, hiệu lực 01/07/2026)
      4. Khoản 8a Điều 154 (Luật 71/2025/QH15, hiệu lực 01/01/2026)
    """
    src = RAW_DIR / "45-2019-QH14.txt"
    text = unicodedata.normalize("NFC", src.read_text(encoding="utf-8")).replace("\u200b", "")

    header = (
        "VĂN BẢN HỢP NHẤT SỐ 18/VBHN-VPQH NGÀY 12/02/2026 — BỘ LUẬT LAO ĐỘNG\n"
        "Hợp nhất Bộ luật Lao động 45/2019/QH14 (hiệu lực 01/01/2021) với:\n"
        "1. Luật Công nghiệp công nghệ số 71/2025/QH15 (hiệu lực 01/01/2026) — bổ sung khoản 8a Điều 154.\n"
        "2. Luật Dân số 113/2025/QH15 (hiệu lực 01/07/2026) — sửa đổi khoản 1 Điều 139.\n"
        "3. Luật Giáo dục nghề nghiệp 124/2025/QH15 (hiệu lực 01/01/2026) — sửa đổi điểm a khoản 2 Điều 59 và khoản 3 Điều 61.\n\n"
    )

    replacements = [
        (
            "phối hợp với cơ sở giáo dục nghề nghiệp đào tạo các trình độ sơ cấp, trung cấp, cao đẳng và các chương trình đào tạo nghề nghiệp khác theo quy định;",
            "phối hợp với cơ sở giáo dục nghề nghiệp đào tạo chương trình giáo dục trung học nghề và các chương trình đào tạo trình độ sơ cấp, trung cấp, cao đẳng theo quy định;",
            "Điều 59.2.a (Luật 124/2025/QH15)",
        ),
        (
            "3. Người sử dụng lao động tuyển người vào học nghề, tập nghề để làm việc cho mình thì không phải đăng ký hoạt động giáo dục nghề nghiệp; không được thu học phí; phải ký hợp đồng đào tạo theo quy định của Luật Giáo dục nghề nghiệp.",
            "3. Người sử dụng lao động tuyển người vào học nghề, tập nghề để làm việc cho mình thì không được thu học phí.",
            "Điều 61.3 (Luật 124/2025/QH15)",
        ),
        (
            "1. Lao động nữ được nghỉ thai sản trước và sau khi sinh con là 06 tháng; thời gian nghỉ trước khi sinh không quá 02 tháng.",
            "1. Lao động nữ được nghỉ thai sản trước và sau khi sinh con là 06 tháng; trường hợp sinh con thứ hai, lao động nữ được nghỉ thai sản trước và sau khi sinh con là 07 tháng; thời gian nghỉ trước khi sinh không quá 02 tháng.",
            "Điều 139.1 (Luật 113/2025/QH15)",
        ),
        (
            "8. Người nước ngoài kết hôn với người Việt Nam và sinh sống trên lãnh thổ Việt Nam.\n9. Trường hợp khác theo quy định của Chính phủ.",
            "8. Người nước ngoài kết hôn với người Việt Nam và sinh sống trên lãnh thổ Việt Nam.\n8a. Nhân lực công nghiệp công nghệ số chất lượng cao theo quy định của pháp luật về công nghiệp công nghệ số.\n9. Trường hợp khác theo quy định của Chính phủ.",
            "Điều 154.8a (Luật 71/2025/QH15)",
        ),
    ]

    for old, new, label in replacements:
        if old not in text:
            raise ValueError(f"Không khớp đoạn gốc cho {label}")
        text = text.replace(old, new, 1)

    out_path = RAW_DIR / "18-VBHN-VPQH.txt"
    out_path.write_text(header + text, encoding="utf-8")
    arts = sorted(set(int(m) for m in re.findall(r"(?m)^Điều\s+(\d+)\.", text)))
    print(f"[OK] Đã tạo {out_path.name}: {len(text):,} chars | {len(arts)} Điều | 4/4 sửa đổi xác minh khớp 100%")
    return out_path


if __name__ == "__main__":
    raise SystemExit(main())
