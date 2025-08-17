from __future__ import annotations

# Події (журнали дій)
EVENT_TYPES = ("feed", "walk", "meds", "vet", "bath", "groom", "other")

# Бітова маска днів тижня: пн=1, вт=2, ср=4, чт=8, пт=16, сб=32, нд=64
DAY_BITS = {0: 1, 1: 2, 2: 4, 3: 8, 4: 16, 5: 32, 6: 64}
ALL_DAYS_MASK = sum(DAY_BITS.values())  # 127

# Назва файла БД всередині internal storage застосунку
DB_FILE = "pet_diary.db"
