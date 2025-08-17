from __future__ import annotations

import os
import sqlite3

from contextlib import contextmanager
from .constants import DB_FILE


def db_path(files_dir: str) -> str:
    """Абсолютний шлях до локальної БД в internal storage застосунку."""
    return os.path.join(files_dir, DB_FILE)


def connect(files_dir: str) -> sqlite3.Connection:
    """Створює підключення до SQLite з ввімкненими зовнішніми ключами."""
    conn = sqlite3.connect(db_path(files_dir))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def session(files_dir: str):
    """Контекст-менеджер: відкриває конекшн, комітить, закриває."""
    conn = connect(files_dir)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
