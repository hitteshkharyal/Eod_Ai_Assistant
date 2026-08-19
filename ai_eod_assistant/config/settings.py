"""Application configuration loaded from environment variables and .env."""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]


def _load_dotenv(path: Path) -> None:
    """Load simple KEY=VALUE pairs without overriding existing environment values."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the AI EOD Assistant."""

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash-lite"
    database_path: str = "ai_eod_assistant/data/eod_assistant.db"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    _load_dotenv(ROOT_DIR / ".env")
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"),
        database_path=os.getenv("DATABASE_PATH", "ai_eod_assistant/data/eod_assistant.db"),
    )
