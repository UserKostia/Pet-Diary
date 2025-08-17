from __future__ import annotations

from typing import Optional, List, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Index

from .base import Base

if TYPE_CHECKING:
    from .event import Event
    from .reminder import Reminder


class Pet(Base):
    __tablename__ = "pets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    birthday: Mapped[Optional[str]] = mapped_column(String(10))  # 'YYYY-MM-DD'
    species: Mapped[Optional[str]] = mapped_column(String(50))
    breed: Mapped[Optional[str]] = mapped_column(String(100))
    notes: Mapped[Optional[str]] = mapped_column(Text)

    events: Mapped[List["Event"]] = relationship(back_populates="pet", cascade="all, delete-orphan")
    reminders: Mapped[List["Reminder"]] = relationship(back_populates="pet", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_pets_name", "name"),
    )
