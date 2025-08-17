# petdiary/backup/__init__.py  (або backup.py, якщо саме так названо)
from __future__ import annotations
import os
import io
import json
import zipfile
import shutil

from pathlib import Path
from datetime import datetime, timezone

from android.app.src.main.python.petdiary.constants import DB_FILE

PHOTOS_DIR = "photos"  # якщо використовуєш


def _abs(files_dir: str, *parts: str) -> str:
    return os.path.join(files_dir, *parts)


def export_backup(files_dir: str) -> bytes:
    db_path = _abs(files_dir, DB_FILE)
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"БД не знайдена за шляхом: {db_path}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as z:
        manifest = {
            "format": "pet-diary-backup",
            "version": 1,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "app": {"name": "Pet Diary", "platform": "android", "app_version": "1.0.0"},
        }
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        z.write(db_path, arcname="db.sqlite3")
        photos_abs = _abs(files_dir, PHOTOS_DIR)
        if os.path.isdir(photos_abs):
            for root, _dirs, files in os.walk(photos_abs):
                for f in files:
                    ap = os.path.join(root, f)
                    rel = os.path.relpath(ap, files_dir)  # photos/...
                    z.write(ap, arcname=rel)
    return buf.getvalue()


def import_backup(files_dir: str, backup_bytes: bytes) -> None:
    tmp_dir = _abs(files_dir, "_import_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    try:
        with zipfile.ZipFile(io.BytesIO(backup_bytes), "r") as z:
            names = z.namelist()
            if "manifest.json" not in names or "db.sqlite3" not in names:
                raise ValueError("Invalid backup")
            manifest = json.loads(z.read("manifest.json").decode("utf-8"))
            if manifest.get("format") != "pet-diary-backup":
                raise ValueError("Unknown format")
            z.extractall(tmp_dir)

        new_db = _abs(tmp_dir, "db.sqlite3")
        dst_db = _abs(files_dir, DB_FILE)
        old_backup = dst_db + ".prev"
        if os.path.exists(dst_db):
            shutil.copy2(dst_db, old_backup)
        shutil.copy2(new_db, dst_db)

        src_ph = _abs(tmp_dir, PHOTOS_DIR)
        dst_ph = _abs(files_dir, PHOTOS_DIR)
        if os.path.exists(src_ph):
            if os.path.exists(dst_ph):
                shutil.rmtree(dst_ph, ignore_errors=True)
            shutil.copytree(src_ph, dst_ph)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
