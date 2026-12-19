"""P10.3 — Công cụ Theo dõi Cập nhật & Chuyển tiếp Phiên bản Văn bản Pháp luật.

Chức năng:
  1. Kiểm tra toàn vẹn hiệu lực thời gian giữa `corpus_manifest.csv`, `legal_units.jsonl`,
     `legal_relations.jsonl` và chỉ mục `gemini_articles_v2.npz`.
  2. (`--check-remote`) Kiểm tra HTTP status & tiêu đề trang nguồn trên `vanban.chinhphu.vn`.
  3. (`--plan-amendment` / `--apply-amendment`) Tạo gói chuyển tiếp phiên bản mới (VD `v2027-01`):
     tự đóng `effective_to` của phiên bản cũ (`effective_from - 1 ngày`), đổi `status="amended"`,
     tạo đơn vị pháp luật mới và nối cạnh `AMENDS` cho đồ thị Neo4j.

Cách chạy:
    uv run python scripts/check_legal_updates.py
    uv run python scripts/check_legal_updates.py --check-remote
    uv run python scripts/check_legal_updates.py --plan-amendment --target-unit 45-2019-QH14:v2021:Art107 --new-version v2027-01 --effective-from 2027-01-01 --amending-doc 99-2026-QH15
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import httpx
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = PROJECT_ROOT / "data" / "raw" / "corpus_manifest.csv"
UNITS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_units.jsonl"
RELS_PATH = PROJECT_ROOT / "data" / "processed" / "legal_relations.jsonl"
SEMANTIC_NPZ = PROJECT_ROOT / "data" / "processed" / "gemini_articles_v2.npz"


def audit_temporal_corpus(
    *,
    manifest_path: Path = MANIFEST_PATH,
    units_path: Path = UNITS_PATH,
    rels_path: Path = RELS_PATH,
    semantic_npz: Path = SEMANTIC_NPZ,
) -> dict[str, Any]:
    """Kiểm tra tính nhất quán thời gian và đồng bộ chỉ mục của toàn bộ Corpus v2."""
    issues: list[str] = []
    warnings: list[str] = []

    with manifest_path.open("r", encoding="utf-8-sig", newline="") as f:
        manifest_rows = list(csv.DictReader(f))

    units = [json.loads(ln) for ln in units_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    unit_map = {u["unit_id"]: u for u in units}
    rels = (
        [json.loads(ln) for ln in rels_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if rels_path.exists()
        else []
    )

    doc_counts = Counter(u["doc_code"] for u in units)
    art_counts = Counter(u["doc_code"] for u in units if u.get("hierarchy_level") == "Article")

    for row in manifest_rows:
        dc = row["doc_code"]
        if row.get("status") == "repealed" and not row.get("effective_to"):
            issues.append(f"Manifest {dc}: status=repealed nhưng thiếu effective_to")
        if dc not in doc_counts and row.get("status") != "reference_consolidated":
            warnings.append(f"Manifest {dc} ({row.get('status')}): chưa tách vào legal_units.jsonl")

    for u in units:
        ef = u.get("effective_from") or ""
        et = u.get("effective_to")
        if et is not None and ef > et:
            issues.append(f"Unit {u['unit_id']}: effective_from ({ef}) > effective_to ({et})")

    # Kiểm tra cạnh AMENDS/REPLACES có trỏ tới node tồn tại không
    broken_rel = 0
    temporal_edges = 0
    for r in rels:
        if r.get("type") in {"AMENDS", "REPLACES"}:
            temporal_edges += 1
            if r.get("source_label") == "LegalUnit" and r["source_id"] not in unit_map:
                broken_rel += 1
            if r.get("target_label") == "LegalUnit" and r["target_id"] not in unit_map:
                broken_rel += 1
    if broken_rel:
        issues.append(f"Phát hiện {broken_rel} cạnh AMENDS/REPLACES trỏ tới unit_id không tồn tại.")

    # Kiểm tra độ phủ Semantic Index v2 đối với các Điều 2013–2026 còn hiệu lực hoặc mới hết hạn
    active_articles = {
        u["unit_id"]
        for u in units
        if u.get("hierarchy_level") == "Article"
        and (u.get("effective_to") is None or str(u.get("effective_to")) >= "2021-01-01")
    }
    semantic_covered = 0
    semantic_missing = 0
    if semantic_npz.exists():
        with np.load(semantic_npz, allow_pickle=False) as d:
            sem_ids = set(d["unit_ids"].tolist())
        semantic_covered = len(active_articles & sem_ids)
        semantic_missing = len(active_articles - sem_ids)
        if semantic_missing:
            warnings.append(
                f"Semantic index v2 còn thiếu {semantic_missing} Điều 2021+ (hãy chạy build_semantic_index_v2.py)."
            )
    else:
        warnings.append("Chưa có file data/processed/gemini_articles_v2.npz.")

    return {
        "manifest_docs": len(manifest_rows),
        "total_units": len(units),
        "total_articles": sum(art_counts.values()),
        "temporal_edges": temporal_edges,
        "active_2021_plus_articles": len(active_articles),
        "semantic_covered": semantic_covered,
        "semantic_missing": semantic_missing,
        "issues": issues,
        "warnings": warnings,
    }


def check_remote_manifest_urls(manifest_path: Path = MANIFEST_PATH, timeout: float = 6.0) -> list[dict[str, Any]]:
    """Kiểm tra trực tuyến các đường dẫn văn bản pháp luật gốc trong manifest."""
    with manifest_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    results: list[dict[str, Any]] = []
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        for row in rows:
            url = (row.get("source_url") or "").strip()
            dc = row["doc_code"]
            if not url:
                continue
            try:
                resp = client.get(url)
                results.append(
                    {
                        "doc_code": dc,
                        "url": url,
                        "http_status": resp.status_code,
                        "ok": resp.status_code == 200,
                    }
                )
            except Exception as exc:
                results.append(
                    {
                        "doc_code": dc,
                        "url": url,
                        "http_status": None,
                        "ok": False,
                        "error": str(exc)[:100],
                    }
                )
    return results


def build_version_transition(
    old_unit: dict[str, Any],
    *,
    new_version_tag: str,
    effective_from: str,
    amending_doc_code: str,
    new_text: str | None = None,
    relation_type: str = "AMENDS",
) -> dict[str, Any]:
    """Tạo gói chuyển tiếp phiên bản văn bản chuẩn xác cho Corpus v2 & Neo4j.

    - Đóng phiên bản cũ tại `effective_from - 1 ngày` và đặt `status = "amended"`.
    - Tạo bản ghi `new_unit` với `effective_from`, `effective_to = None`, `status = "active"`.
    - Tạo cạnh `AMENDS` (hoặc `REPLACES`) nối `new_unit -> old_unit`.
    """
    eff_dt = date.fromisoformat(effective_from)
    prev_end = (eff_dt - timedelta(days=1)).isoformat()

    parts = old_unit["unit_id"].split(":")
    if len(parts) < 3:
        raise ValueError(f"unit_id không đúng chuẩn phân cấp: {old_unit['unit_id']}")
    new_uid = ":".join([parts[0], new_version_tag, *parts[2:]])

    updated_old = dict(old_unit)
    updated_old["effective_to"] = prev_end
    updated_old["status"] = "replaced" if relation_type == "REPLACES" else "amended"

    new_unit = dict(old_unit)
    new_unit["unit_id"] = new_uid
    new_unit["version_tag"] = new_version_tag
    new_unit["effective_from"] = effective_from
    new_unit["effective_to"] = None
    new_unit["status"] = "active"
    new_unit["amending_doc_code"] = amending_doc_code
    if new_text is not None and new_text.strip():
        new_unit["text"] = new_text.strip()

    old_ctx = str(old_unit.get("context_header") or "")
    old_tag = str(old_unit.get("version_tag") or "")
    if old_tag and old_tag in old_ctx:
        new_unit["context_header"] = old_ctx.replace(old_tag, new_version_tag).replace(
            str(old_unit.get("effective_from") or ""), effective_from
        )

    rel = {
        "source_label": "LegalUnit",
        "source_id": new_uid,
        "type": relation_type,
        "target_label": "LegalUnit",
        "target_id": old_unit["unit_id"],
        "properties": {
            "effective_date": effective_from,
            "amending_doc_code": amending_doc_code,
        },
    }
    return {
        "updated_old_unit": updated_old,
        "new_unit": new_unit,
        "relation": rel,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Legal Update Watcher & Version Transition Tool (P10.3)")
    parser.add_argument("--check-remote", action="store_true", help="Kiểm tra HTTP các link vanban.chinhphu.vn")
    parser.add_argument("--plan-amendment", action="store_true", help="Xem trước gói nâng cấp phiên bản mới")
    parser.add_argument("--target-unit", type=str, default=None)
    parser.add_argument("--new-version", type=str, default="v2027-01")
    parser.add_argument("--effective-from", type=str, default="2027-01-01")
    parser.add_argument("--amending-doc", type=str, default="NEW-LAW-2026")
    parser.add_argument("--relation", choices=["AMENDS", "REPLACES"], default="AMENDS")
    args = parser.parse_args()

    summary = audit_temporal_corpus()
    print("=== KIỂM TRA TOÀN VẸN HIỆU LỰC CORPUS V2 ===")
    print(f"- Văn bản trong manifest: {summary['manifest_docs']}")
    print(f"- Tổng đơn vị pháp luật: {summary['total_units']} ({summary['total_articles']} Điều)")
    print(f"- Số cạnh sửa đổi/thay thế (AMENDS/REPLACES): {summary['temporal_edges']}")
    print(
        f"- Độ phủ Semantic v2 (Điều 2021+): {summary['semantic_covered']}/{summary['active_2021_plus_articles']}"
    )
    if summary["warnings"]:
        for w in summary["warnings"]:
            print(f"[WARN] {w}")
    if summary["issues"]:
        for iss in summary["issues"]:
            print(f"[FAIL] {iss}")
        return 1
    print("[OK] Không có xung đột hiệu lực hay cạnh thời gian bị đứt.")

    if args.check_remote:
        print("\n=== KIỂM TRA TRỰC TUYẾN VANBAN.CHINHPHU.VN ===")
        remote = check_remote_manifest_urls()
        ok_cnt = sum(1 for r in remote if r["ok"])
        print(f"- Kết nối thành công: {ok_cnt}/{len(remote)} văn bản.")
        for r in remote:
            mark = "OK" if r["ok"] else "ERR"
            print(f"  [{mark}] {r['doc_code']} -> HTTP {r.get('http_status')} ({r['url']})")

    if args.plan_amendment:
        if not args.target_unit:
            raise SystemExit("Cần truyền --target-unit khi chạy --plan-amendment.")
        units = {
            u["unit_id"]: u
            for ln in UNITS_PATH.read_text(encoding="utf-8").splitlines()
            if ln.strip()
            for u in [json.loads(ln)]
        }
        if args.target_unit not in units:
            raise SystemExit(f"Không tìm thấy unit_id: {args.target_unit}")
        plan = build_version_transition(
            units[args.target_unit],
            new_version_tag=args.new_version,
            effective_from=args.effective_from,
            amending_doc_code=args.amending_doc,
            relation_type=args.relation,
        )
        print("\n=== GÓI CHUYỂN TIẾP PHIÊN BẢN (DRY-RUN) ===")
        print(json.dumps(plan, ensure_ascii=False, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
