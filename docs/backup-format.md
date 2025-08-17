# Pet Diary Backup Format (`.pdiary`)

The backup file is a **ZIP** with the following structure:

```
backup.pdiary
├─ manifest.json         # required metadata
├─ db.sqlite3            # required: full SQLite DB
└─ photos/               # optional: copied photo files (if app stores them externally)
```

## `manifest.json` schema
```json
{
  "format": "pet-diary-backup",
  "version": 1,
  "exported_at": "2025-08-17T00:00:00Z",
  "app": {
    "name": "Pet Diary",
    "platform": "android",
    "app_version": "1.0.0"
  }
}
```

- `format` — must be exactly `"pet-diary-backup"`.
- `version` — format version (integer). Increment when structure changes.
- `exported_at` — ISO-8601 UTC timestamp.
- `app` — informational fields.

## Creation / Restore (reference implementation)
- Implemented in Python (Chaquopy): `petdiary.backup.export_backup(...)` and `import_backup(...)`.
- **Export**: write `manifest.json`, copy `db.sqlite3`, recursively add `photos/` (if present).
- **Import**: validate manifest/format, extract to temp, atomically replace local DB, replace `photos/` directory.
  - Previous DB is saved as `pet_diary.db.prev`.

## Optional encryption / integrity (future)
- Encryption: AES zip or custom envelope (`.pdiary.enc`). Key derived from user password.
- Integrity: add `sha256` of `db.sqlite3` and each file to the manifest.

## Compatibility
- The same `.pdiary` file can be imported on iOS v2 (Swift app), preserving 100% of data.
