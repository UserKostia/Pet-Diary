from __future__ import annotations
from typing import Optional
from sqlalchemy import select

from ..db.db import get_session
from ..db.models.outbox import Outbox
from ..db.helpers.helper import asdict_outbox


def enqueue_local(files_dir: str, title: str, body: str, when_iso: Optional[str] = None) -> int:
    with get_session(files_dir) as db:
        item = Outbox(kind="local", status="PENDING", scheduled_at=when_iso, title=title, body=body)
        db.add(item)
        db.commit()
        db.refresh(item)
        return item.id


def enqueue_telegram(files_dir: str, chat_id: str, body: str, when_iso: Optional[str] = None) -> int:
    with get_session(files_dir) as db:
        item = Outbox(kind="telegram", status="PENDING", scheduled_at=when_iso, target=chat_id, body=body)
        db.add(item)
        db.commit()
        db.refresh(item)
        return item.id


def list_due(files_dir: str, now_iso: Optional[str] = None, limit: int = 50) -> list[dict]:
    """
    Повертаємо задачі, яким вже час виконуватись.
    """
    # Фільтрацію по даті краще робити у Python (рядок ISO порівнюється лексично коректно).
    with get_session(files_dir) as db:
        stmt = select(Outbox).where(Outbox.status.in_(("PENDING", "FAILED", "QUEUED"))).order_by(Outbox.id.asc()).limit(limit)
        rows = db.execute(stmt).scalars().all()
        if now_iso:
            rows = [r for r in rows if (r.scheduled_at is None) or (r.scheduled_at <= now_iso)]
        return [asdict_outbox(r) for r in rows]


def mark(files_dir: str, item_id: int, status: str, last_error: Optional[str] = None, inc_attempt: bool = False) -> bool:
    with get_session(files_dir) as db:
        item = db.get(Outbox, item_id)
        if not item:
            return False
        item.status = status
        item.last_error = last_error
        if inc_attempt:
            item.attempts = (item.attempts or 0) + 1
        db.commit()
        return True
