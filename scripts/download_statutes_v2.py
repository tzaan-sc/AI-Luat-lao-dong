"""P7.3 — Tra cứu & tải toàn văn chính thống 7 văn bản bổ sung Corpus v2 từ `vanban.chinhphu.vn`.

Danh sách văn bản Corpus v2:
  1. 41-2024-QH15      — Luật Bảo hiểm xã hội 2024 (hiệu lực 01/07/2025)
  2. 12-2022-ND-CP     — Nghị định 12/2022/NĐ-CP xử phạt VPHC lĩnh vực lao động, BHXH (17/01/2022)
  3. 74-2024-ND-CP     — Nghị định 74/2024/NĐ-CP mức lương tối thiểu vùng (01/07/2024 – 31/12/2025)
  4. 293-2025-ND-CP    — Nghị định 293/2025/NĐ-CP mức lương tối thiểu vùng mới (từ 01/01/2026)
  5. 10-2020-TT-BLDTBXH — Thông tư 10/2020/TT-BLĐTBXH hướng dẫn BLLĐ về nội dung HĐLĐ, HĐTT (01/01/2021)
  6. 84-2015-QH13      — Luật An toàn, vệ sinh lao động 2015 (01/07/2016)
  7. 50-2024-QH15      — Luật Công đoàn 2024 (01/07/2025)

Cách chạy:
    uv run python scripts/download_statutes_v2.py --discover
    uv run python scripts/download_statutes_v2.py
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

SEARCH_URL = "https://vanban.chinhphu.vn/he-thong-van-ban"

# (doc_code, query_so_ky_hieu, known_docid_or_None) — 100% đã xác minh trên vanban.chinhphu.vn
V2_STATUTES: list[tuple[str, str, str | None]] = [
    ("41-2024-QH15", "41/2024/QH15", "211199"),
    ("12-2022-ND-CP", "12/2022/NĐ-CP", "205182"),
    ("74-2024-ND-CP", "74/2024/NĐ-CP", "210536"),
    ("293-2025-ND-CP", "293/2025/NĐ-CP", "215832"),
    ("84-2015-QH13", "84/2015/QH13", "180606"),
    ("50-2024-QH15", "50/2024/QH15", "212478"),
    ("158-2025-ND-CP", "158/2025/NĐ-CP", "214189"),
]


def discover_docid(client: httpx.Client, code_query: str) -> list[tuple[str, str]]:
    """Tra cứu docid chính xác trên vanban.chinhphu.vn bằng POST WebForms (khớp đúng số ký hiệu)."""
    r0 = client.get(SEARCH_URL)
    soup0 = BeautifulSoup(r0.text, "lxml")
    form_data = {
        i.get("name"): i.get("value", "")
        for i in soup0.select("input[type=hidden]")
        if i.get("name")
    }
    form_data["ctrl_191017_163$txtSearchKeyword"] = code_query
    form_data["ctrl_191017_163$btnSearch"] = "Tìm kiếm"
    r1 = client.post(SEARCH_URL, data=form_data)
    soup1 = BeautifulSoup(r1.text, "lxml")

    exact: list[tuple[str, str]] = []
    fallback: list[tuple[str, str]] = []
    seen: set[str] = set()
    for a in soup1.select("a[href]"):
        href = a.get("href", "")
        m = re.search(r"docid=(\d+)", href)
        if not m or m.group(1) in seen:
            continue
        did = m.group(1)
        txt = a.get_text(" ", strip=True)
        seen.add(did)
        if code_query.lower() in txt.lower():
            exact.append((did, txt[:140]))
        else:
            fallback.append((did, txt[:140]))
    return exact or fallback[:5]


def find_attachment_urls(html: str, base_url: httpx.URL) -> list[str]:
    urls: list[str] = []
    for match in re.finditer(
        r"""(?:href|src)=["']([^"']+?(?:\.pdf|\.docx?)(?:\?[^"']*)?)["']""",
        html,
        flags=re.IGNORECASE,
    ):
        full = str(base_url.join(match.group(1)))
        if "chinhphu.vn" in full.lower() and full not in urls:
            urls.append(full)
    return urls


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Trích xuất text số sạch trực tiếp từ PDF (không OCR nếu PDF có text layer)."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    pages = [(p.extract_text() or "").strip() for p in reader.pages]
    return "\n".join(p for p in pages if p)


def extract_text_from_docx(docx_path: Path) -> str:
    from docx import Document

    doc = Document(str(docx_path))
    return "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover & download Corpus v2 statutes (P7.3)")
    parser.add_argument("--discover", action="store_true", help="Chỉ tra cứu docid & kiểm tra nguồn")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
    }

    with httpx.Client(follow_redirects=True, timeout=35.0, headers=headers) as client:
        for doc_code, query_str, known_id in V2_STATUTES:
            docid = known_id
            if not docid:
                hits = discover_docid(client, query_str)
                print(f"[DISCOVER] {doc_code:20s} ({query_str}) -> {hits[:3]}")
                if hits:
                    docid = hits[0][0]
            else:
                print(f"[KNOWN]    {doc_code:20s} ({query_str}) -> docid={docid}")

            if not docid:
                continue

            url = f"https://vanban.chinhphu.vn/?pageid=27160&docid={docid}"
            resp = client.get(url)
            if resp.status_code != 200:
                print(f"  [WARN] HTTP {resp.status_code} for {url}")
                continue
            soup = BeautifulSoup(resp.text, "lxml")
            title_el = soup.select_one("title")
            atts = find_attachment_urls(resp.text, resp.url)
            print(f"  url={url} | title={(title_el.get_text(strip=True) if title_el else '')[:90]}")
            print(f"  attachments={atts}")

            if args.discover:
                continue

            (RAW_DIR / f"{doc_code}.html").write_text(resp.text, encoding="utf-8")
            extracted_txt = ""
            # Ưu tiên .docx trước, rồi .pdf có text layer sạch
            sorted_atts = sorted(
                atts,
                key=lambda u: 0 if u.lower().endswith(".docx") else (1 if u.lower().endswith(".pdf") else 2),
            )
            for idx, att_url in enumerate(sorted_atts):
                ext = ".docx" if ".docx" in att_url.lower() else (
                    ".pdf" if ".pdf" in att_url.lower() else ".doc"
                )
                suffix = "" if idx == 0 else f"_{idx + 1}"
                dest = RAW_DIR / f"{doc_code}{suffix}{ext}"
                r_att = client.get(att_url)
                if r_att.status_code == 200 and len(r_att.content) > 4000:
                    dest.write_bytes(r_att.content)
                    print(f"  [OK] Saved {dest.name} ({len(r_att.content)/1024:.1f} KB)")
                    if not extracted_txt and ext == ".docx":
                        extracted_txt = extract_text_from_docx(dest)
                    elif not extracted_txt and ext == ".pdf":
                        txt_try = extract_text_from_pdf(dest)
                        if len(txt_try) > 1000 and "Điều" in txt_try:
                            extracted_txt = txt_try
                            print(f"  [OK] Clean PDF text layer: {len(extracted_txt):,} chars")
                        else:
                            print(f"  [INFO] PDF appears scanned/short text ({len(txt_try)} chars)")

            if extracted_txt:
                txt_path = RAW_DIR / f"{doc_code}.txt"
                txt_path.write_text(extracted_txt, encoding="utf-8")
                art_cnt = len(re.findall(r"(?m)^\s*Điều\s+\d+[a-zđ]?\.", extracted_txt))
                print(f"  [OK] Wrote {txt_path.name} ({len(extracted_txt):,} chars, ~{art_cnt} Điều)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
