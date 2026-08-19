"""Database engine/session helpers with safe initialization."""
from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from ai_eod_assistant.config.settings import get_settings
from ai_eod_assistant.database.models import Base


def _ensure_sqlite_parent(database_url: str) -> None:
    if not database_url.startswith("sqlite:///"):
        return
    db_path = Path(database_url.removeprefix("sqlite:///"))
    db_path.parent.mkdir(parents=True, exist_ok=True)


def get_engine(database_url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine for the configured SQLite database."""
    url = database_url or get_settings().database_url
    _ensure_sqlite_parent(url)
    return create_engine(url, future=True, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})


def initialize_database(engine: Engine | None = None) -> None:
    """Create missing tables without dropping existing data."""
    Base.metadata.create_all(engine or get_engine())


def get_session_factory(engine: Engine | None = None) -> sessionmaker[Session]:
    """Return a configured SQLAlchemy session factory."""
    return sessionmaker(bind=engine or get_engine(), autoflush=False, autocommit=False, future=True)
