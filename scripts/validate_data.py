"""Kiểm định tính hợp lệ của file dữ liệu JSONL theo JSON Schema của dự án.

Cách chạy:
    uv run python scripts/validate_data.py --kind benchmark --file data/benchmark/sample_benchmark.jsonl
    uv run python scripts/validate_data.py --kind legal --file data/processed/legal_units.jsonl
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_MAP = {
    "benchmark": PROJECT_ROOT / "data" / "schemas" / "benchmark_item_schema.json",
    "legal": PROJECT_ROOT / "data" / "schemas" / "legal_document_schema.json",
}


def validate_jsonl(data_path: Path, schema_path: Path) -> tuple[int, list[str]]:
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:
        raise SystemExit(
            "Thiếu thư viện `jsonschema`. Hãy chạy `uv sync` trước khi kiểm định."
        ) from exc

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    errors: list[str] = []
    count = 0
    for lineno, line in enumerate(data_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        count += 1
        try:
            item = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"Dòng {lineno}: JSON không hợp lệ ({e})")
            continue

        for err in validator.iter_errors(item):
            loc = ".".join(str(p) for p in err.path) or "<root>"
            errors.append(f"Dòng {lineno} ({loc}): {err.message}")

    return count, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm định dữ liệu JSONL theo Schema CT-LegalRAG")
    parser.add_argument("--kind", choices=list(SCHEMA_MAP.keys()), required=True)
    parser.add_argument("--file", type=Path, required=True)
    args = parser.parse_args()

    data_path = args.file if args.file.is_absolute() else PROJECT_ROOT / args.file
    if not data_path.exists():
        print(f"[FAIL] Không tìm thấy file: {data_path}")
        return 1

    count, errors = validate_jsonl(data_path, SCHEMA_MAP[args.kind])
    if errors:
        print(f"[FAIL] Tìm thấy {len(errors)} lỗi trên {count} bản ghi trong {data_path.name}:")
        for msg in errors:
            print(f"  - {msg}")
        return 1

    print(f"[OK] {count} bản ghi trong {data_path.name} hoàn toàn hợp lệ theo {SCHEMA_MAP[args.kind].name}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
