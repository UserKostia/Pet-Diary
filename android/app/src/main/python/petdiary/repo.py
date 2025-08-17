from __future__ import annotations
from typing import Optional
from datetime import datetime
from .db import session


# --------- PETS ---------
def add_pet(files_dir: str, name: str, birthday: Optional[str]=None,
            species: Optional[str]=None, breed: Optional[str]=None,
            notes: Optional[str]=None) -> int:
    """Створює улюбленця та повертає його id."""
    with session(files_dir) as conn:
        cur = conn.execute(
            "INSERT INTO pets(name,birthday,species,breed,notes) VALUES(?,?,?,?,?)",
            (name, birthday, species, breed, notes),
        )
        return cur.lastrowid


def list_pets(files_dir: str, q: Optional[str]=None) -> list[dict]:
    """Повертає список улюбленців. q — фільтр по name (LIKE)."""
    with session(files_dir) as conn:
        if q:
            cur = conn.execute("SELECT * FROM pets WHERE name LIKE ? ORDER BY name", (f"%{q}%",))
        else:
            cur = conn.execute("SELECT * FROM pets ORDER BY name")
        return [dict(r) for r in cur.fetchall()]


def update_pet(files_dir: str, pet_id: int, **fields) -> bool:
    if not fields: return True
    cols, vals = zip(*[(k, v) for k, v in fields.items() if v is not None])
    sets = ", ".join([f"{k}=?" for k in cols])
    with session(files_dir) as conn:
        conn.execute(f"UPDATE pets SET {sets} WHERE id=?", (*vals, pet_id))
    return True


def delete_pet(files_dir: str, pet_id: int) -> bool:
    with session(files_dir) as conn:
        conn.execute("DELETE FROM pets WHERE id=?", (pet_id,))
    return True


# --------- EVENTS ---------
def add_event(files_dir: str, pet_id: int, event_type: str,
              occurred_at: Optional[str]=None, notes: Optional[str]=None) -> int:
    """Додає подію (прогулянка/корм/тощо). occurred_at ISO, якщо None — now()."""
    occurred_at = occurred_at or datetime.now().isoformat(timespec="minutes")
    with session(files_dir) as conn:
        cur = conn.execute(
            "INSERT INTO events(pet_id,event_type,occurred_at,notes) VALUES(?,?,?,?)",
            (pet_id, event_type, occurred_at, notes),
        )
        return cur.lastrowid


def list_events(files_dir: str, pet_id: Optional[int]=None,
                event_type: Optional[str]=None,
                date_from: Optional[str]=None, date_to: Optional[str]=None,
                limit: int=200) -> list[dict]:
    sql = "SELECT * FROM events WHERE 1=1"
    args: list = []
    if pet_id is not None:
        sql += " AND pet_id=?"; args.append(pet_id)
    if event_type:
        sql += " AND event_type LIKE ?"; args.append(f"%{event_type}%")
    if date_from:
        sql += " AND occurred_at >= ?"; args.append(date_from)
    if date_to:
        sql += " AND occurred_at <= ?"; args.append(date_to)
    sql += " ORDER BY occurred_at DESC LIMIT ?"; args.append(limit)
    with session(files_dir) as conn:
        cur = conn.execute(sql, args)
        return [dict(r) for r in cur.fetchall()]
