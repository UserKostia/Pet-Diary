from __future__ import annotations
from typing import Optional, Iterable
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_session
from models.pet import Pet
from models.event import Event


# --------- PETS ---------
def add_pet(files_dir: str, name: str, birthday: Optional[str] = None,
            species: Optional[str] = None, breed: Optional[str] = None,
            notes: Optional[str] = None) -> int:
    """
    Створюємо об’єкт Pet і додаємо в сесію. SQLAlchemy сам згенерує INSERT.
    """
    with get_session(files_dir) as db:  # type: Session
        pet = Pet(name=name, birthday=birthday, species=species, breed=breed, notes=notes)
        db.add(pet)
        db.commit()
        db.refresh(pet)  # витягне id
        return pet.id


def list_pets(files_dir: str, q: Optional[str] = None) -> list[dict]:
    """
    SELECT генерується через select(Pet) і фільтри ORM.
    """
    with get_session(files_dir) as db:
        stmt = select(Pet)
        if q:
            stmt = stmt.where(Pet.name.like(f"%{q}%"))
        stmt = stmt.order_by(Pet.name)
        rows = db.execute(stmt).scalars().all()
        return [_asdict_pet(p) for p in rows]


def update_pet(files_dir: str, pet_id: int, **fields) -> bool:
    """
    Дістаємо Pet по id, оновлюємо поля, commit.
    """
    if not fields:
        return True
    with get_session(files_dir) as db:
        pet = db.get(Pet, pet_id)
        if not pet:
            return False
        for k, v in fields.items():
            if v is not None and hasattr(pet, k):
                setattr(pet, k, v)
        db.commit()
        return True


def delete_pet(files_dir: str, pet_id: int) -> bool:
    with get_session(files_dir) as db:
        pet = db.get(Pet, pet_id)
        if not pet:
            return False
        db.delete(pet)
        db.commit()
        return True


# --------- EVENTS ---------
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
        return [_asdict_event(e) for e in rows]


# --------- helpers ---------
def _asdict_pet(p: Pet) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "birthday": p.birthday,
        "species": p.species,
        "breed": p.breed,
        "notes": p.notes,
    }


def _asdict_event(e: Event) -> dict:
    return {
        "id": e.id,
        "pet_id": e.pet_id,
        "event_type": e.event_type,
        "occurred_at": e.occurred_at,
        "notes": e.notes,
    }
