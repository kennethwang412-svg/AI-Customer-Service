from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

from pycore.core import BaseSettings

ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT_DIR / ".env"

load_dotenv(ENV_FILE, override=False)


class AppSettings(BaseSettings):
    app_name: str = "smart-service-backend"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = "sqlite+aiosqlite:///./app.db"
    cors_origins: list[str] = ["http://localhost:5173"]
    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_model_name: str = "qwen-plus-latest"
    embedding_model_name: str = "text-embedding-v4"
    rerank_model_name: str = "gte-rerank"
    qa_direct_threshold: float = 0.8
    clarification_max_rounds: int = 2


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_list(value: str | None, default: list[str]) -> list[str]:
    if not value:
        return default
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return default
    return parsed if isinstance(parsed, list) else default


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings(
        debug=_parse_bool(os.getenv("DEBUG"), False),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        database_url=os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./app.db"),
        cors_origins=_parse_list(os.getenv("CORS_ORIGINS"), ["http://localhost:5173"]),
        dashscope_api_key=os.getenv("DASHSCOPE_API_KEY", ""),
        dashscope_base_url=os.getenv(
            "DASHSCOPE_BASE_URL",
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
        ),
        llm_model_name=os.getenv("LLM_MODEL_NAME", "qwen-plus-latest"),
        embedding_model_name=os.getenv("EMBEDDING_MODEL_NAME", "text-embedding-v4"),
        rerank_model_name=os.getenv("RERANK_MODEL_NAME", "gte-rerank"),
        qa_direct_threshold=float(os.getenv("QA_DIRECT_THRESHOLD", "0.8")),
        clarification_max_rounds=int(os.getenv("CLARIFICATION_MAX_ROUNDS", "2")),
    )
