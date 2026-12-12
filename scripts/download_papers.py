"""Tải các bài báo khoa học open-access (PDF) vào `docs/literature/pdfs/` (đã gitignore).

Cách chạy:
    uv run python scripts/download_papers.py            # Tải nhóm bài cốt lõi (relevance_score = 5)
    uv run python scripts/download_papers.py --all      # Tải toàn bộ bài open-access có trong danh sách
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import httpx

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_ROOT / "docs" / "literature" / "pdfs"

# Nhóm cốt lõi (4 bài mỏ neo 2026 + các bài relevance_score = 5 ở 4 trụ cột)
CORE_PAPERS = [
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
        "direct_urls": ["https://aclanthology.org/2026.acl-long.1738.pdf"],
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
    {
        "id": "P05",
        "filename": "P05_Nguyen2026_ViLegalExpert.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2609.39189.pdf"],
    },
    {
        "id": "P10",
        "filename": "P10_Magesh2025_HallucinationFree_LegalRAG.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2405.20362.pdf"],
    },
    {
        "id": "P15",
        "filename": "P15_Pham2026_Informatica_Ontology_Legal_KG.pdf",
        "landing_url": "https://doi.org/10.15388/25-INFOR617",
    },
    {
        "id": "P21",
        "filename": "P21_Martim2025_SAT_GraphRAG_Legal_Temporal.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2505.00039.pdf"],
    },
    {
        "id": "P22",
        "filename": "P22_Martim2025_Deterministic_Legal_Agents_TKG.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2510.06002.pdf"],
    },
    {
        "id": "P30",
        "filename": "P30_Holzenberger2020_SARA_Statutory_Reasoning.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2005.05257.pdf"],
    },
    {
        "id": "P31",
        "filename": "P31_Sun2022_ConditionalQA.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2110.06884.pdf"],
    },
    {
        "id": "P34",
        "filename": "P34_Yan2024_CRAG_Corrective_RAG.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2401.15884.pdf"],
    },
    {
        "id": "P37",
        "filename": "P37_Kirichenko2025_AbstentionBench.pdf",
        "direct_urls": ["https://arxiv.org/pdf/2506.09038.pdf"],
    },
]

# Nhóm bổ trợ (tải thêm khi chạy với cờ --all)
EXTRA_ARXIV_PAPERS = [
    ("P06", "P06_Dong2025_VLegalBench.pdf", "2512.14554"),
    ("P07", "P07_Duong2026_ViLegalNLI.pdf", "2605.00116"),
    ("P08", "P08_NguyenBa2024_VN_Legal_IR.pdf", "2409.13699"),
    ("P09", "P09_Pipitone2024_LegalBenchRAG.pdf", "2408.10343"),
    ("P11", "P11_Chen2024_BGE_M3.pdf", "2402.03216"),
    ("P16", "P16_Edge2024_Microsoft_GraphRAG.pdf", "2404.16130"),
    ("P17", "P17_Guo2024_LightRAG.pdf", "2410.05779"),
    ("P18", "P18_Gutierrez2025_HippoRAG2.pdf", "2502.14802"),
    ("P19", "P19_He2024_GRetriever.pdf", "2402.07630"),
    ("P20", "P20_Qwen2025_Qwen3_TechReport.pdf", "2505.09388"),
    ("P23", "P23_Rasmussen2025_Zep_Temporal_KG.pdf", "2501.13956"),
    ("P24", "P24_Han2025_TGRAG.pdf", "2510.13590"),
    ("P25", "P25_Li2025_TGRAG_Dynamic.pdf", "2508.01680"),
    ("P26", "P26_Zhu2025_STAR_RAG.pdf", "2510.16715"),
    ("P27", "P27_Kim2025_ChronoRAG.pdf", "2508.18748"),
    ("P28", "P28_Zhang2024_MRAG.pdf", "2412.15540"),
    ("P29", "P29_Wang2026_IARAG.pdf", "2606.06044"),
    ("P32", "P32_Guha2023_LegalBench.pdf", "2308.11462"),
    ("P33", "P33_Asai2024_SelfRAG.pdf", "2310.11511"),
    ("P35", "P35_Es2024_RAGAS.pdf", "2309.15217"),
    ("P36", "P36_Wen2025_Abstention_Survey.pdf", "2407.18418"),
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
    parser = argparse.ArgumentParser(description="Tải PDF bài báo open-access cho CT-LegalRAG")
    parser.add_argument("--all", action="store_true", help="Tải cả nhóm bài bổ trợ ngoài nhóm cốt lõi")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = list(CORE_PAPERS)
    if args.all:
        for pid, fname, aid in EXTRA_ARXIV_PAPERS:
            targets.append({"id": pid, "filename": fname, "direct_urls": [f"https://arxiv.org/pdf/{aid}.pdf"]})

    headers = {"User-Agent": "CT-LegalRAG-Research/0.1 (academic literature helper)"}
    with httpx.Client(follow_redirects=True, timeout=30.0, headers=headers) as client:
        for paper in targets:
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
                    print(f"[MANUAL] {paper['id']}: mở trình duyệt -> {resp.url}")
                except Exception as exc:
                    print(f"[ERR]    {paper['id']} ({landing}): {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
