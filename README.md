# Pet Diary — Offline‑First (Android w/ Python via Chaquopy) + iOS v2

A personal, **serverless** pet diary that works **100% offline**. All data lives on the device (SQLite).  
Local reminders run without internet; optional **Telegram** messages to selected people are queued locally and sent when a connection is available.  
Android is implemented now (Kotlin UI + embedded Python with Chaquopy). **iOS** is planned for v2 (Swift/SwiftUI) with the same backup format.

---

## ✨ Features
- **Offline‑first**: no server, no account. Everything stored locally.
- **Pets & Events**: add pets, log walks/feeding/meds/etc.
- **Reminders**: local notifications via `AlarmManager`/`NotificationManager` (no internet required).
- **Telegram notifications**: pick who’s “on duty today”; messages are queued locally and sent by `WorkManager` when internet is available.
- **Backup & Restore**: single portable file `*.pdiary` (ZIP with `manifest.json`, `db.sqlite3`, optional `photos/`). Move to a new phone without data loss.
- **Privacy**: secrets (bot token, chat IDs) stored only on device (EncryptedSharedPreferences).

---

## 🧰 Tech Stack (current)
**Android**
- Kotlin, AndroidX (AppCompat/Lifecycle/Activity or Compose)
- Local notifications: `AlarmManager`, `BroadcastReceiver`, `NotificationManager`
- Background work: `WorkManager` (with `NetworkType.CONNECTED` for Telegram)
- Storage Access Framework (SAF) for backup/export/import
- HTTP client: OkHttp (or Retrofit)
- Secrets: EncryptedSharedPreferences
- Build: Gradle + **Chaquopy** plugin (bundles Python)

**Python (embedded via Chaquopy)**
- stdlib only: `sqlite3`, `json`, `zipfile`, `datetime`, `io`, `shutil`
- Local package: `petdiary` (DB, migrations, repo, reminders, outbox, backup)

**iOS (v2, planned)**
- Swift/SwiftUI, SQLite (`sqlite3` or GRDB)
- Local notifications: `UNUserNotificationCenter`
- Networking: `URLSession` (Telegram Bot API)
- Keychain for secrets
- Same backup file format `.pdiary`

---

## 📦 Repository Layout
```
pet-diary/
├─ README.md
├─ docs/
│  └─ backup-format.md            # detailed .pdiary spec (TBD)
├─ android/                       # Android Studio project
│  ├─ app/
│  │  ├─ src/main/java/com/example/petdiary/...   # Kotlin (UI, Alarm, WorkManager)
│  │  ├─ src/main/python/petdiary/                # Python backend (Chaquopy)
│  │  │  ├─ __init__.py
│  │  │  ├─ constants.py
│  │  │  ├─ db.py
│  │  │  ├─ migrations.py
│  │  │  ├─ repo.py
│  │  │  ├─ reminders.py
│  │  │  ├─ outbox.py
│  │  │  └─ backup.py
│  │  ├─ src/main/res/...
│  │  ├─ build.gradle
│  ├─ build.gradle
│  └─ settings.gradle
├─ ios/                           # reserved for v2 (Swift/SwiftUI project)
└─ shared/
   ├─ schema/backup.manifest.example.json
   └─ samples/sample-backup.pdiary
```

---

## 🚀 Getting Started (Android, Windows)
1. **Install** Android Studio (latest) and open `pet-diary/android`.
2. In `android/build.gradle` (Project), add Chaquopy to `buildscript`:
   ```gradle
   buildscript {
     repositories { google(); mavenCentral() }
     dependencies {
       classpath "com.android.tools.build:gradle:8.5.1"
       classpath "com.chaquo.python:gradle:15.0.1"
     }
   }
   ```
3. In `android/app/build.gradle`:
   ```gradle
   plugins {
     id 'com.android.application'
     id 'org.jetbrains.kotlin.android'
     id 'com.chaquo.python'      // <-- enable Chaquopy
   }

   android {
     namespace "com.example.petdiary"
     compileSdk 34
     defaultConfig {
       applicationId "com.example.petdiary"
       minSdk 24
       targetSdk 34
       versionCode 1
       versionName "1.0"
     }
   }

   python {
     // Optional: point to system Python for build steps
     // buildPython "C:/Python311/python.exe"
     pip {
       // Only stdlib is required now; add packages here if needed later
       // install "httpx", "aiosmtplib"
     }
   }
   ```
4. **Python sources** go under `android/app/src/main/python/petdiary/` (create the folder and files above).
5. **Manifest permissions** (notifications, internet, boot completed):
   ```xml
   <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
   <uses-permission android:name="android.permission.INTERNET"/>
   <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>

   <application ...>
     <receiver android:name=".alarm.AlarmReceiver" android:exported="false"/>
     <receiver android:name=".alarm.BootReceiver" android:enabled="true" android:exported="false">
       <intent-filter>
         <action android:name="android.intent.action.BOOT_COMPLETED"/>
       </intent-filter>
     </receiver>
   </application>
   ```
6. **Initialize DB** once on app start (Kotlin):
   ```kotlin
   if (!Python.isStarted()) Python.start(AndroidPlatform(this))
   val py = Python.getInstance()
   py.getModule("petdiary.migrations").callAttr("init_db", filesDir.absolutePath)
   ```
7. **Run** the app. You should be able to add pets/events and create local reminders.

---

## 🔔 Notifications
- **Local**: schedule via `AlarmManager.setExactAndAllowWhileIdle(...)` to trigger a `BroadcastReceiver` showing a notification channel `petdiary.reminders`.
- **Telegram**: enqueue from Kotlin via Python:
  ```kotlin
  Python.getInstance().getModule("petdiary.outbox")
      .callAttr("enqueue_telegram", filesDir.absolutePath, chatId, "Today you're on duty", null)
  ```
  A periodic `WorkManager` job with `NetworkType.CONNECTED` pulls due items from `outbox` and sends them via Telegram Bot API (OkHttp/Retrofit).

---

## 💾 Backup / Restore
- **Format**: `.pdiary` (ZIP) with `manifest.json`, `db.sqlite3`, and optional `photos/`.
- **Export** (Kotlin): call Python `export_backup(...)`, then save bytes via SAF `CreateDocument`.
- **Import** (Kotlin): pick a `.pdiary` via SAF `OpenDocument`, pass bytes to Python `import_backup(...)`. Database is replaced atomically; a previous copy is saved as `pet_diary.db.prev`.

---

## 🔐 Secrets
- Store `TELEGRAM_BOT_TOKEN` and default `CHAT_ID` in **EncryptedSharedPreferences**.
- Do **not** commit secrets to VCS.
- Provide a small settings screen to set/update/test the token and chat id.

---

## 📚 Python package (`petdiary/`)
- `constants.py` — event types, day bitmasks, outbox constants.
- `db.py` — SQLite connection/session helpers.
- `migrations.py` — schema creation & future upgrades (PRAGMA `user_version`).
- `repo.py` — CRUD for pets and events.
- `reminders.py` — reminder rows + `next_trigger(...)` calculations.
- `outbox.py` — enqueue/due/mark for local & Telegram messages.
- `backup.py` — export/import `.pdiary` files.

---

## 🗺️ Roadmap (short)
- **A**: Core (DB, CRUD, Reminders, Local notifications).
- **B**: Outbox + Telegram worker (+ settings screen).
- **C**: Backup/Restore UI (SAF), optional encryption.
- **D**: Nice UI (lists/forms), polishing.
- **E**: iOS v2 (Swift/SwiftUI, same backup format).

---

## 📝 License
Personal use for now (TBD). You may adapt the code for your own family use. Add a LICENSE file when ready.

---

## 🙌 Credits
Built with ❤️ using Kotlin + Chaquopy (Python) as an offline‑first family app.
