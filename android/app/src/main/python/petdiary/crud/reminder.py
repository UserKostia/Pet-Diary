from __future__ import annotations
from typing import Optional
from sqlalchemy import select

from ..db.db import get_session
from ..db.models.reminder import Reminder
from ..db.helpers.helper import asdict_reminder


def add_reminder(
    files_dir: str,
    pet_id: int,
    rtype: str,
    time_of_day: str,   # "HH:MM"
    days_mask: int,     # бітова маска
    notes: Optional[str] = None,
) -> int:
    with get_session(files_dir) as db:
        r = Reminder(pet_id=pet_id, type=rtype, time_of_day=time_of_day, days_mask=days_mask, notes=notes)
        db.add(r)
        db.commit()
        db.refresh(r)
        return r.id


def list_reminders(files_dir: str, pet_id: Optional[int] = None) -> list[dict]:
    with get_session(files_dir) as db:
        stmt = select(Reminder)
        if pet_id is not None:
            stmt = stmt.where(Reminder.pet_id == pet_id)
        stmt = stmt.order_by(Reminder.id)
        rows = db.execute(stmt).scalars().all()
        return [asdict_reminder(r) for r in rows]


def update_reminder(files_dir: str, reminder_id: int, **fields) -> bool:
    if not fields:
        return True
    with get_session(files_dir) as db:
        r = db.get(Reminder, reminder_id)
        if not r:
            return False
        for k, v in fields.items():
            if v is not None and hasattr(r, k):
                setattr(r, k, v)
        db.commit()
        return True


def delete_reminder(files_dir: str, reminder_id: int) -> bool:
    with get_session(files_dir) as db:
        r = db.get(Reminder, reminder_id)
        if not r:
            return False
        db.delete(r)
        db.commit()
        return True
