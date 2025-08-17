from __future__ import annotations

from typing import Optional, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Text, ForeignKey

from .base import Base

if TYPE_CHECKING:
    from .pet import Pet


class Reminder(Base):
    __tablename__ = "reminders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id", ondelete="CASCADE"))
    type: Mapped[str] = mapped_column(String(32))                # walk/feed/...
    time_of_day: Mapped[str] = mapped_column(String(5))          # 'HH:MM'
    days_mask: Mapped[int] = mapped_column(Integer)              # бітова маска
    notes: Mapped[Optional[str]] = mapped_column(Text)

    pet: Mapped["Pet"] = relationship(back_populates="reminders")
