from __future__ import annotations

from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Text, Index

from .base import Base


class Outbox(Base):
    __tablename__ = "outbox"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    kind: Mapped[str] = mapped_column(String(16))                # 'local' | 'telegram'
    status: Mapped[str] = mapped_column(String(12), default="PENDING")  # PENDING/QUEUED/SENT/FAILED
    scheduled_at: Mapped[Optional[str]] = mapped_column(String(19))     # ISO datetime
    target: Mapped[Optional[str]] = mapped_column(String(255))   # chat_id
    title: Mapped[Optional[str]] = mapped_column(String(200))
    body: Mapped[Optional[str]] = mapped_column(Text)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[Optional[str]] = mapped_column(Text)

    __table_args__ = (
        Index("ix_outbox_status_time", "status", "scheduled_at"),
    )
