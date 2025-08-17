from __future__ import annotations

from typing import Dict, Any

from ..models.pet import Pet
from ..models.event import Event
from ..models.outbox import Outbox
from ..models.reminder import Reminder


def asdict_pet(p: Pet) -> Dict[str, Any]:
    return {
        "id": p.id,
        "name": p.name,
        "birthday": p.birthday,
        "species": p.species,
        "breed": p.breed,
        "notes": p.notes,
    }


def asdict_event(e: Event) -> Dict[str, Any]:
    return {
        "id": e.id,
        "pet_id": e.pet_id,
        "event_type": e.event_type,
        "occurred_at": e.occurred_at,
        "notes": e.notes,
    }


def asdict_reminder(r: Reminder) -> Dict[str, Any]:
    return {
        "id": r.id,
        "pet_id": r.pet_id,
        "type": r.type,
        "time_of_day": r.time_of_day,
        "days_mask": r.days_mask,
        "notes": r.notes,
    }


def asdict_outbox(o: Outbox) -> Dict[str, Any]:
    return {
        "id": o.id,
        "kind": o.kind,
        "status": o.status,
        "scheduled_at": o.scheduled_at,
        "target": o.target,
        "title": o.title,
        "body": o.body,
        "attempts": o.attempts,
        "last_error": o.last_error,
    }
