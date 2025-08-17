# petdiary/models/db.py
from __future__ import annotations

import os

from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DB_FILE = "pet_diary.db"


def _sqlite_url(files_dir: str) -> str:
    # абсолютний шлях -> URL для SQLAlchemy
    abs_path = os.path.abspath(os.path.join(files_dir, DB_FILE))
    return f"sqlite+pysqlite:///{abs_path}"


@lru_cache
def get_engine_for_dir(files_dir: str):
    return create_engine(_sqlite_url(files_dir), echo=False, future=True)


def get_session(files_dir: str) -> Session:
    engine = get_engine_for_dir(files_dir)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)
    return SessionLocal()
