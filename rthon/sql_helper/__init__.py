"""SQLAlchemy 2.x database engine for 777 RTHON (@Source_R777 | Dev: @QQCQQC)."""
from __future__ import annotations
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
try:
    from sqlalchemy.orm import declarative_base
except ImportError:
    from sqlalchemy.ext.declarative import declarative_base
from ..Config import Config
from ..core.logger import logging

LOGS = logging.getLogger(__name__)
BASE = declarative_base()
ENGINE = None

def _normalize_db_url(raw_url: str | None) -> str:
    url = (raw_url or "").strip() or "sqlite:///./data/rthon.db"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    if url.startswith("sqlite:///"):
        Path(url.replace("sqlite:///", "", 1)).parent.mkdir(parents=True, exist_ok=True)
    return url

def start() -> scoped_session:
    global ENGINE
    database_url = _normalize_db_url(getattr(Config, "DB_URI", None))
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    ENGINE = create_engine(database_url, connect_args=connect_args, pool_pre_ping=True)
    BASE.metadata.create_all(bind=ENGINE)
    return scoped_session(sessionmaker(bind=ENGINE, autoflush=False, expire_on_commit=False))

try:
    SESSION = start()
except Exception as e:
    LOGS.error("Database initialization failed: %s", e)
    SESSION = None
