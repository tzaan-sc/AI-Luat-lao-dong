"""Tải toàn văn chính thống các văn bản pháp luật từ Cổng TTĐT Chính phủ (`vanban.chinhphu.vn`).

Lưu file gốc (PDF/HTML sạch) vào `data/raw/` (đã nằm trong `.gitignore`).
Cách chạy:
    uv run python scripts/download_statutes.py
"""

from __future__ import annotations

import re
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

STATUTES = [
    ("45-2019-QH14", "https://vanban.chinhphu.vn/?pageid=27160&docid=198540"),
    ("18-VBHN-VPQH", "https://vanban.chinhphu.vn/?pageid=27160&docid=217002"),
    ("145-2020-ND-CP", "https://vanban.chinhphu.vn/?pageid=27160&docid=201967"),
    ("38-2013-QH13", "https://vanban.chinhphu.vn/?pageid=27160&docid=171410"),
    ("74-2025-QH15", "https://vanban.chinhphu.vn/?pageid=27160&docid=214560"),
    ("337-2025-ND-CP", "https://vanban.chinhphu.vn/?pageid=27160&docid=216284"),
    ("10-2012-QH13", "https://vanban.chinhphu.vn/?pageid=27160&docid=164627"),
]


def extract_clean_text_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    # Các vùng chứa toàn văn phổ biến trên vanban.chinhphu.vn
    candidates = [
        soup.select_one(".detail-content"),
        soup.select_one("#divContentDoc"),
        soup.select_one(".doc-detail-content"),
        soup.select_one(".content-doc"),
        soup.select_one(".vbpl-detail-content"),
    ]
    container = next((c for c in candidates if c and len(c.get_text(strip=True)) > 500), None)
    if container is None:
        return ""
    lines = [line.strip() for line in container.get_text("\n").splitlines() if line.strip()]
    return "\n".join(lines)


def find_attachment_urls(html: str, base_url: httpx.URL) -> list[str]:
    urls: list[str] = []
    # Tìm link file đính kèm trên datafiles.chinhphu.vn hoặc đuôi pdf/docx/doc
    for match in re.finditer(
        r"""(?:href|src)=["']([^"']+?(?:\.pdf|\.docx?)(?:\?[^"']*)?)["']""",
        html,
        flags=re.IGNORECASE,
    ):
        full = str(base_url.join(match.group(1)))
        if "chinhphu.vn" in full.lower() and full not in urls:
            urls.append(full)
    return urls


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    headers = {
        "User-Agent": "CT-LegalRAG-Research/0.1 (Vietnamese legal corpus collection)",
        "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
    }

    with httpx.Client(follow_redirects=True, timeout=30.0, headers=headers) as client:
        for doc_code, url in STATUTES:
            print(f"\n=== {doc_code} ({url}) ===")
            try:
                resp = client.get(url)
                if resp.status_code != 200:
                    print(f"  [WARN] HTTP {resp.status_code}")
                    continue
                html = resp.text
                # Lưu HTML gốc để đối chiếu/parse
                html_path = RAW_DIR / f"{doc_code}.html"
                html_path.write_text(html, encoding="utf-8")

                clean_txt = extract_clean_text_from_html(html)
                if clean_txt:
                    txt_path = RAW_DIR / f"{doc_code}.txt"
                    txt_path.write_text(clean_txt, encoding="utf-8")
                    print(f"  [OK] HTML text -> {txt_path.name} ({len(clean_txt):,} chars)")
                else:
                    print(f"  [INFO] HTML saved ({len(html):,} chars); checking PDF/DOCX attachments...")

                attachments = find_attachment_urls(html, resp.url)
                print(f"  [INFO] Found {len(attachments)} attachment link(s): {attachments}")
                for idx, att_url in enumerate(attachments):
                    ext = ".pdf" if ".pdf" in att_url.lower() else (
                        ".docx" if ".docx" in att_url.lower() else ".doc"
                    )
                    suffix = "" if idx == 0 else f"_{idx + 1}"
                    dest = RAW_DIR / f"{doc_code}{suffix}{ext}"
                    r_att = client.get(att_url)
                    if r_att.status_code == 200 and len(r_att.content) > 5_000:
                        dest.write_bytes(r_att.content)
                        print(f"  [OK] Attachment -> {dest.name} ({len(r_att.content) / 1024:.1f} KB)")
                    else:
                        print(f"  [WARN] Attachment failed ({r_att.status_code}): {att_url}")
            except Exception as exc:
                print(f"  [ERR] {doc_code}: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
