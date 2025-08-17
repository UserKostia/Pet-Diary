from __future__ import annotations
from typing import Optional, Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.db import get_session
from ..db.models.pet import Pet

from ..db.helpers.helper import asdict_pet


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
        return [asdict_pet(p) for p in rows]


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
