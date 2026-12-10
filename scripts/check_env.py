"""Kiểm tra nhanh môi trường & trạng thái các dịch vụ Phase 0 (Qdrant, Neo4j, MLflow, LLM).

Cách chạy:
    uv run python scripts/check_env.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def check_http(name: str, url: str, timeout: float = 3.0) -> tuple[bool, str]:
    import urllib.error
    import urllib.request

    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return True, f"HTTP {resp.status} ({url})"
    except urllib.error.HTTPError as e:
        # Một số endpoint như /v1/models có thể cần auth nhưng server vẫn sống
        if e.code in (401, 403):
            return True, f"Reachable HTTP {e.code} ({url})"
        return False, f"HTTP {e.code} ({url})"
    except Exception as e:
        return False, f"Không kết nối được ({url}): {e}"


def check_neo4j(uri: str, user: str, password: str) -> tuple[bool, str]:
    try:
        from neo4j import GraphDatabase
    except ImportError:
        return False, "Chưa cài gói `neo4j` (chạy `uv sync`)"

    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        driver.close()
        return True, f"Kết nối Bolt thành công ({uri})"
    except Exception as e:
        return False, f"Lỗi kết nối Neo4j ({uri}): {e}"


def load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def main() -> int:
    print("=" * 72)
    print("CT-LegalRAG — KIỂM TRA MÔI TRƯỜNG PHASE 0")
    print("=" * 72)
    print(f"Python: {sys.version.split()[0]}")
    print(f"Project root: {PROJECT_ROOT}")

    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_env_file(env_path)
        print("[OK]   Đã tìm thấy file .env")
    else:
        print("[WARN] Chưa có file .env (hãy chạy: Copy-Item .env.example .env)")

    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333").rstrip("/")
    neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD", "ct_legalrag_dev_password")
    mlflow_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000").rstrip("/")
    llm_base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")

    checks = [
        ("Qdrant", *check_http("Qdrant", f"{qdrant_url}/readyz")),
        ("Neo4j", *check_neo4j(neo4j_uri, neo4j_user, neo4j_password)),
        ("MLflow", *check_http("MLflow", f"{mlflow_uri}/health")),
        ("LLM Endpoint", *check_http("LLM", f"{llm_base_url}/models")),
    ]

    print("-" * 72)
    all_ok = True
    for name, ok, detail in checks:
        status = "OK  " if ok else "FAIL"
        print(f"[{status}] {name:14s}: {detail}")
        if not ok:
            all_ok = False

    print("=" * 72)
    if all_ok:
        print("Tất cả dịch vụ đã sẵn sàng!")
        return 0

    print("Một số dịch vụ chưa chạy. Gợi ý:")
    print("  1. Khởi chạy Qdrant/Neo4j/MLflow: docker compose up -d")
    print("  2. Khởi chạy LLM local (Ollama):  ollama serve  &&  ollama pull qwen3:4b")
    print("     (hoặc trỏ LLM_BASE_URL trong .env sang endpoint vLLM / Cloud GPU)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
