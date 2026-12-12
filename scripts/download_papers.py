"""Tải các bài báo khoa học open-access (PDF) vào `docs/literature/pdfs/` (đã gitignore).

Cách chạy:
    uv run python scripts/download_papers.py
"""

from __future__ import annotations

import re
from pathlib import Path

import httpx

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_ROOT / "docs" / "literature" / "pdfs"

ANCHOR_PAPERS = [
    {
        "id": "P01",
        "filename": "P01_Nguyen2026_NLLP_VN_Labour_QA.pdf",
        "direct_urls": [
            "https://arxiv.org/pdf/2609.27376.pdf",
            "https://aclanthology.org/2026.nllp-1.21.pdf",
        ],
    },
    {
        "id": "P02",
        "filename": "P02_Chen2026_ACL_LegalGraphRAG.pdf",
        "direct_urls": [
            "https://aclanthology.org/2026.acl-long.1738.pdf",
        ],
    },
    {
        "id": "P03",
        "filename": "P03_Pham2026_DSJ_VN_Legal_KGRAG.pdf",
        "landing_url": "https://doi.org/10.59232/DST-V5I1P101",
    },
    {
        "id": "P04",
        "filename": "P04_Pham2026_SJCS_VN_Labor_SelfReflection.pdf",
        "landing_url": "https://doi.org/10.64539/sjcs.v2i1.2026.380",
    },
]


def save_if_pdf(client: httpx.Client, url: str, dest: Path) -> bool:
    try:
        resp = client.get(url)
        ctype = resp.headers.get("content-type", "").lower()
        if resp.status_code == 200 and ("pdf" in ctype or resp.content[:4] == b"%PDF"):
            dest.write_bytes(resp.content)
            size_kb = len(resp.content) / 1024
            print(f"[OK]     {dest.name} ({size_kb:.1f} KB) <- {resp.url}")
            return True
        print(f"[SKIP]   {dest.name}: HTTP {resp.status_code} ({ctype}) <- {resp.url}")
        return False
    except Exception as exc:
        print(f"[ERR]    {dest.name} ({url}): {exc}")
        return False


def extract_pdf_url_from_html(html: str, base_url: httpx.URL) -> str | None:
    patterns = [
        r'name=["\']citation_pdf_url["\']\s+content=["\']([^"\']+)["\']',
        r'content=["\']([^"\']+)["\']\s+name=["\']citation_pdf_url["\']',
        r'href=["\']([^"\']+?/article/download/[^"\']+)["\']',
        r'href=["\']([^"\']+?\.pdf(?:\?[^"\']*)?)["\']',
    ]
    for pat in patterns:
        match = re.search(pat, html, flags=re.IGNORECASE)
        if match:
            return str(base_url.join(match.group(1)))
    return None


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "CT-LegalRAG-Research/0.1 (academic literature helper)"}

    with httpx.Client(follow_redirects=True, timeout=30.0, headers=headers) as client:
        for paper in ANCHOR_PAPERS:
            dest = OUT_DIR / paper["filename"]
            if dest.exists() and dest.stat().st_size > 10_000:
                print(f"[EXISTS] {dest.name} ({dest.stat().st_size / 1024:.1f} KB)")
                continue

            downloaded = False
            for url in paper.get("direct_urls", []):
                if save_if_pdf(client, url, dest):
                    downloaded = True
                    break

            if downloaded:
                continue

            landing = paper.get("landing_url")
            if landing:
                try:
                    resp = client.get(landing)
                    if resp.status_code == 200 and resp.content[:4] == b"%PDF":
                        dest.write_bytes(resp.content)
                        print(f"[OK]     {dest.name} ({len(resp.content)/1024:.1f} KB) <- {resp.url}")
                        continue
                    if resp.status_code == 200:
                        pdf_url = extract_pdf_url_from_html(resp.text, resp.url)
                        if pdf_url and save_if_pdf(client, pdf_url, dest):
                            continue
                    print(
                        f"[MANUAL] {paper['id']}: cần mở trực tiếp trên trình duyệt -> {resp.url}"
                    )
                except Exception as exc:
                    print(f"[ERR]    {paper['id']} ({landing}): {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
