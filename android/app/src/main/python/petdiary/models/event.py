from __future__ import annotations

from typing import Optional, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Index, ForeignKey

from .base import Base

if TYPE_CHECKING:
    from .pet import Pet


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id", ondelete="CASCADE"))
    event_type: Mapped[str] = mapped_column(String(32))          # feed/walk/...
    occurred_at: Mapped[str] = mapped_column(String(19))         # ISO 'YYYY-MM-DDTHH:MM:SS'
    notes: Mapped[Optional[str]] = mapped_column(Text)

    pet: Mapped["Pet"] = relationship(back_populates="events")

    __table_args__ = (
        Index("ix_events_pet_time", "pet_id", "occurred_at"),
    )
