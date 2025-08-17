from __future__ import annotations

import os

from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from .constants import DB_FILE


def _sqlite_url(files_dir: str) -> str:
    # абсолютний шлях -> URL для SQLAlchemy
    abs_path = os.path.abspath(os.path.join(files_dir, DB_FILE))
    # три слеші для абсолютного шляху
    return f"sqlite+pysqlite:///{abs_path}"


@lru_cache
def _engine_for_dir(files_dir: str):
    # echo=False щоби не спамити логами; постав True для дебагу
    return create_engine(_sqlite_url(files_dir), echo=False, future=True)


def get_session(files_dir: str) -> Session:
    """Отримати нову ORM-сесію."""
    engine = _engine_for_dir(files_dir)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)
    return SessionLocal()
