from __future__ import annotations

from sqlalchemy import text

from ...db import get_engine_for_dir
from ..base import Base
from ..pet import Pet
from ..event import Event
from ..reminder import Reminder
from ..outbox import Outbox


# підніми це число, коли змінюватимеш схему
SCHEMA_VERSION = 1


def init_db(files_dir: str) -> bool:
    engine = get_engine_for_dir(files_dir)
    # створюємо таблиці, яких нема
    Base.metadata.create_all(engine)

    # зберігаємо версію схеми у user_version
    with engine.connect() as conn:
        ver = conn.execute(text("PRAGMA user_version")).scalar_one()
        if ver is None or ver < SCHEMA_VERSION:
            conn.execute(text(f"PRAGMA user_version = {SCHEMA_VERSION}"))
            conn.commit()
    return True
