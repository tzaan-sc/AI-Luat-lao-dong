"""Cấu hình trung tâm cho CT-LegalRAG (đọc từ `.env` và `configs/experiment.yaml`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EXPERIMENT_CONFIG = PROJECT_ROOT / "configs" / "experiment.yaml"


class Settings(BaseSettings):
    """Thiết lập kết nối hạ tầng và mô hình từ biến môi trường."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    project_env: str = "development"
    default_reference_date: str = "2026-12-10"
    random_seed: int = 42

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_collection_name: str = "vn_labor_law_termination"

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "ct_legalrag_dev_password"
    neo4j_database: str = "neo4j"

    # MLflow
    mlflow_tracking_uri: str = "http://localhost:5000"
    mlflow_experiment_name: str = "ct-legalrag-labor-law"

    # LLM (OpenAI-compatible: Ollama / vLLM / Cloud API)
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"
    llm_model: str = "qwen3:4b"
    llm_fallback_models: str = ""  # Danh sách model dự phòng phân cách dấu phẩy khi gặp lỗi 429/quota
    llm_temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    llm_max_tokens: int = 2048
    llm_timeout_seconds: int = 120

    # Embedding & Reranker (trỏ tới Kaggle GPU server để máy local không cần GPU CUDA)
    embedding_model: str = "BAAI/bge-m3"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"
    embedding_device: str = "cpu"
    embedder_base_url: str = ""  # Để trống -> tự dùng LLM_BASE_URL (khi dùng Kaggle unified gateway)
    reranker_base_url: str = ""  # Để trống -> tự dùng LLM_BASE_URL (khi dùng Kaggle unified gateway)

    # Production Safety & Observability (Phase 10 — P10.4)
    rate_limit_enabled: bool = True
    rate_limit_rpm: int = Field(default=60, ge=1, le=10000)
    log_json_requests: bool = True


def load_experiment_config(path: Path | None = None) -> dict[str, Any]:
    """Đọc cấu hình thực nghiệm từ file YAML."""
    config_path = path or DEFAULT_EXPERIMENT_CONFIG
    with config_path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_settings() -> Settings:
    """Trả về đối tượng Settings đã nạp từ môi trường."""
    return Settings()
