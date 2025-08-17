from __future__ import annotations

from .db import _engine_for_dir
from .models.base import Base


def init_db(files_dir: str) -> bool:
    """
    Створює відсутні таблиці згідно з ORM-моделями.
    """
    engine = _engine_for_dir(files_dir)
    Base.metadata.create_all(engine)
    return True
