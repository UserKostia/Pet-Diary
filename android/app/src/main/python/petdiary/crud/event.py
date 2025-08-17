from __future__ import annotations
from typing import Optional
from datetime import datetime

from sqlalchemy import select

from ..db.db import get_session
from ..db.models.event import Event

from ..db.helpers.helper import asdict_event


def add_event(files_dir: str, pet_id: int, event_type: str,
              occurred_at: Optional[str] = None, notes: Optional[str] = None) -> int:
    occurred_at = occurred_at or datetime.now().isoformat(timespec="seconds")
    with get_session(files_dir) as db:
        ev = Event(pet_id=pet_id, event_type=event_type, occurred_at=occurred_at, notes=notes)
        db.add(ev)
        db.commit()
        db.refresh(ev)
        return ev.id


def list_events(
        files_dir: str,
        pet_id: Optional[int] = None,
        event_type: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        limit: int = 200
) -> list[dict]:
    with get_session(files_dir) as db:
        stmt = select(Event)
        if pet_id is not None:
            stmt = stmt.where(Event.pet_id == pet_id)
        if event_type:
            stmt = stmt.where(Event.event_type.like(f"%{event_type}%"))
        if date_from:
            stmt = stmt.where(Event.occurred_at >= date_from)
        if date_to:
            stmt = stmt.where(Event.occurred_at <= date_to)
        stmt = stmt.order_by(Event.occurred_at.desc()).limit(limit)
        rows = db.execute(stmt).scalars().all()
        return [asdict_event(e) for e in rows]
