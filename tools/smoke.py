# tools/smoke.py
# CLI-smoke для перевірки Python шару без Android.
# Працює на Windows/PC: python -m tools.smoke <команда> [опції]
from __future__ import annotations

import json
import argparse

from pathlib import Path
from datetime import datetime

# --- імпорти з урахуванням різних варіантів структури ---
try:
    # якщо зроблено фасад у db/__init__.py
    from android.app.src.main.python.petdiary.db import init_db  # type: ignore
except Exception:
    # fallback на конкретний модуль ініціалізації
    from android.app.src.main.python.petdiary.db.models.init.init_db import init_db  # type: ignore

# CRUD
from android.app.src.main.python.petdiary.crud.pet import add_pet, list_pets, update_pet, delete_pet
from android.app.src.main.python.petdiary.crud.event import add_event, list_events
from android.app.src.main.python.petdiary.crud.reminder import add_reminder, list_reminders, update_reminder, delete_reminder
from android.app.src.main.python.petdiary.crud.outbox import enqueue_local, enqueue_telegram, list_due as outbox_due, mark as outbox_mark

# helpers
try:
    # якщо є time/mask утиліти
    from petdiary.helpers.timeplan import mask_weekdays, next_trigger  # type: ignore
except Exception:
    mask_weekdays = lambda: 31  # пн-пт
    def next_trigger(now, hhmm, mask): return now

# backup
try:
    from android.app.src.main.python.petdiary.backup.backup import export_backup, import_backup
except Exception as e:
    raise SystemExit(f"Не знайдено petdiary.backup: {e}")


def pretty(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


# ---------------- Команди ----------------

def cmd_init(args):
    init_db(args.files_dir)
    print(f"DB initialized at: {Path(args.files_dir).resolve()}")


def cmd_seed(args):
    init_db(args.files_dir)
    pid = add_pet(args.files_dir, name="Боня", birthday="2020-06-01", species="dog", breed="corgi", notes="любит сир")
    add_event(args.files_dir, pet_id=pid, event_type="walk")
    rid = add_reminder(args.files_dir, pet_id=pid, rtype="walk", time_of_day="08:00", days_mask=mask_weekdays())
    print("Seed complete.")
    pretty({
        "pets": list_pets(args.files_dir),
        "events": list_events(args.files_dir, pet_id=pid),
        "reminders": list_reminders(args.files_dir, pet_id=pid),
    })


def cmd_list(args):
    data = {
        "pets": list_pets(args.files_dir),
        "events": list_events(args.files_dir, pet_id=args.pet_id) if args.pet_id else list_events(args.files_dir, limit=50),
        "reminders": list_reminders(args.files_dir, pet_id=args.pet_id) if args.pet_id else list_reminders(args.files_dir),
    }
    pretty(data)


def cmd_outbox(args):
    if args.action == "enqueue_local":
        oid = enqueue_local(args.files_dir, title=args.title or "Test", body=args.body or "Hello", when_iso=args.when)
        print(f"Enqueued local id={oid}")
    elif args.action == "enqueue_telegram":
        if not args.chat_id:
            raise SystemExit("--chat-id обов'язковий для enqueue_telegram")
        oid = enqueue_telegram(args.files_dir, chat_id=args.chat_id, body=args.body or "Hello", when_iso=args.when)
        print(f"Enqueued telegram id={oid}")
    elif args.action == "due":
        pretty(outbox_due(args.files_dir, now_iso=args.now))
    elif args.action == "mark":
        if args.item_id is None or not args.status:
            raise SystemExit("--item-id та --status обов'язкові для mark")
        ok = outbox_mark(args.files_dir, args.item_id, args.status, args.error or None, args.inc_attempt)
        print("marked" if ok else "not found")


def cmd_backup(args):
    if args.sub == "export":
        data = export_backup(args.files_dir)
        out = Path(args.output or "pet-diary-backup.pdiary").resolve()
        out.write_bytes(data)
        print(f"Backup exported: {out}")
    elif args.sub == "import":
        inp = Path(args.input).resolve()
        if not inp.exists():
            raise SystemExit(f"File not found: {inp}")
        data = inp.read_bytes()
        import_backup(args.files_dir, data)
        print("Backup imported.")


# ---------------- CLI ----------------

def build_parser():
    p = argparse.ArgumentParser(description="PetDiary smoke CLI")
    p.add_argument("--files-dir", default=".", help="де лежить БД (за замовчуванням: поточна тека)")

    sub = p.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="створити БД/таблиці")
    p_init.set_defaults(func=cmd_init)

    p_seed = sub.add_parser("seed", help="додати тестові дані (пет, подія, нагадування)")
    p_seed.set_defaults(func=cmd_seed)

    p_list = sub.add_parser("list", help="вивести списки pets/events/reminders")
    p_list.add_argument("--pet-id", type=int)
    p_list.set_defaults(func=cmd_list)

    p_ob = sub.add_parser("outbox", help="керування чергою")
    p_ob.add_argument("action", choices=["enqueue_local", "enqueue_telegram", "due", "mark"])
    p_ob.add_argument("--title")
    p_ob.add_argument("--body")
    p_ob.add_argument("--when", help="ISO datetime")
    p_ob.add_argument("--chat-id")
    p_ob.add_argument("--now")
    p_ob.add_argument("--item-id", type=int)
    p_ob.add_argument("--status", choices=["PENDING", "QUEUED", "SENT", "FAILED"])
    p_ob.add_argument("--error")
    p_ob.add_argument("--inc-attempt", action="store_true")
    p_ob.set_defaults(func=cmd_outbox)

    p_bk = sub.add_parser("backup", help="експорт/імпорт бекапу")
    pb_sub = p_bk.add_subparsers(dest="sub", required=True)
    p_exp = pb_sub.add_parser("export", help="експорт у файл .pdiary")
    p_exp.add_argument("-o", "--output", help="шлях для збереження")
    p_exp.set_defaults(func=cmd_backup)
    p_imp = pb_sub.add_parser("import", help="імпорт з файлу .pdiary")
    p_imp.add_argument("-i", "--input", required=True, help="шлях до .pdiary")
    p_imp.set_defaults(func=cmd_backup)

    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    # нормалізуємо files_dir
    args.files_dir = str(Path(args.files_dir).resolve())
    args.func(args)


if __name__ == "__main__":
    main()
