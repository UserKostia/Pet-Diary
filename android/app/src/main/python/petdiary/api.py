from __future__ import annotations
from typing import Optional, List, Dict

from .db import init_db as _init_db

# CRUD імпорти
from .crud.pet import add_pet as _add_pet, list_pets as _list_pets, update_pet as _update_pet, delete_pet as _delete_pet
from .crud.event import add_event as _add_event, list_events as _list_events
from .crud.reminder import (
    add_reminder as _add_reminder,
    list_reminders as _list_reminders,
    update_reminder as _update_reminder,
    delete_reminder as _delete_reminder,
)
from .crud.outbox import (
    enqueue_local as _enqueue_local,
    enqueue_telegram as _enqueue_telegram,
    list_due as _list_outbox_due,
    mark as _mark_outbox,
)

from .backup.backup import export_backup as _export_backup, import_backup as _import_backup


# ---------- INIT ----------
def init_db(files_dir: str) -> bool:
    """Створює таблиці, якщо їх немає. Викликати один раз на старті апки."""
    return _init_db(files_dir)


# ---------- PETS ----------
def create_pet(files_dir: str, name: str, birthday: Optional[str] = None,
               species: Optional[str] = None, breed: Optional[str] = None,
               notes: Optional[str] = None) -> int:
    return _add_pet(files_dir, name, birthday, species, breed, notes)


def get_pets(files_dir: str, q: Optional[str] = None) -> List[Dict]:
    return _list_pets(files_dir, q)


def update_pet(files_dir: str, pet_id: int, **fields) -> bool:
    return _update_pet(files_dir, pet_id, **fields)


def delete_pet(files_dir: str, pet_id: int) -> bool:
    return _delete_pet(files_dir, pet_id)


# ---------- EVENTS ----------
def add_event(files_dir: str, pet_id: int, event_type: str,
              occurred_at: Optional[str] = None, notes: Optional[str] = None) -> int:
    return _add_event(files_dir, pet_id, event_type, occurred_at, notes)


def get_events(files_dir: str, pet_id: Optional[int] = None,
               event_type: Optional[str] = None, date_from: Optional[str] = None,
               date_to: Optional[str] = None, limit: int = 200) -> List[Dict]:
    return _list_events(files_dir, pet_id, event_type, date_from, date_to, limit)


# ---------- REMINDERS ----------
def add_reminder(files_dir: str, pet_id: int, rtype: str, time_of_day: str,
                 days_mask: int, notes: Optional[str] = None) -> int:
    return _add_reminder(files_dir, pet_id, rtype, time_of_day, days_mask, notes)


def get_reminders(files_dir: str, pet_id: Optional[int] = None) -> List[Dict]:
    return _list_reminders(files_dir, pet_id)


def update_reminder(files_dir: str, reminder_id: int, **fields) -> bool:
    return _update_reminder(files_dir, reminder_id, **fields)


def delete_reminder(files_dir: str, reminder_id: int) -> bool:
    return _delete_reminder(files_dir, reminder_id)


# ---------- OUTBOX ----------
def enqueue_local(files_dir: str, title: str, body: str, when_iso: Optional[str] = None) -> int:
    return _enqueue_local(files_dir, title, body, when_iso)


def enqueue_telegram(files_dir: str, chat_id: str, body: str, when_iso: Optional[str] = None) -> int:
    return _enqueue_telegram(files_dir, chat_id, body, when_iso)


def list_outbox_due(files_dir: str, now_iso: Optional[str] = None, limit: int = 50) -> List[Dict]:
    return _list_outbox_due(files_dir, now_iso, limit)


def mark_outbox(files_dir: str, item_id: int, status: str, last_error: Optional[str] = None, inc_attempt: bool = False) -> bool:
    return _mark_outbox(files_dir, item_id, status, last_error, inc_attempt)


# ---------- BACKUP ----------
def export_backup(files_dir: str) -> bytes:
    return _export_backup(files_dir)


def import_backup(files_dir: str, backup_bytes: bytes) -> None:
    _import_backup(files_dir, backup_bytes)
