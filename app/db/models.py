"""ORM models for sync pipeline, state, and notification flow."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import BigInteger, Boolean, DateTime, Enum, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class IngestStatus(StrEnum):
    """Catalog ingest status."""

    started = "started"
    success = "success"
    failed = "failed"


class EventType(StrEnum):
    """Event type for outbound Telegram notifications."""

    new_match = "new_match"
    price_drop = "price_drop"
    flags_changed = "flags_changed"


class IngestRun(Base):
    """Represents one catalog synchronization execution."""

    __tablename__ = "ingest_runs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_last_modified: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[IngestStatus] = mapped_column(Enum(IngestStatus), default=IngestStatus.started)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    processed_rows: Mapped[int] = mapped_column(Integer, default=0)
    changed_rows: Mapped[int] = mapped_column(Integer, default=0)


class CommodityState(Base):
    """Current tracked state for one product RN."""

    __tablename__ = "commodity_state"

    nncommodif: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    smnfcode: Mapped[str | None] = mapped_column(String(128), index=True, nullable=True)
    modifname: Mapped[str] = mapped_column(String(512))
    total_rest: Mapped[int] = mapped_column(Integer, default=0)
    price_value: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    price_field: Mapped[str] = mapped_column(String(64))
    is_sellout: Mapped[bool] = mapped_column(Boolean, default=False)
    is_old_per_name: Mapped[bool] = mapped_column(Boolean, default=False)
    territory_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    stock_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class NotifyEvent(Base):
    """Event queued/sent to Telegram."""

    __tablename__ = "notify_events"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    event_type: Mapped[EventType] = mapped_column(Enum(EventType))
    nncommodif: Mapped[int] = mapped_column(BigInteger, index=True)
    old_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    new_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    old_flags: Mapped[str | None] = mapped_column(String(64), nullable=True)
    new_flags: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class OrderIntent(Base):
    """Short-lived callback payload storage for Telegram actions."""

    __tablename__ = "order_intents"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    nncommodif: Mapped[int] = mapped_column(BigInteger)
    territory_id: Mapped[int] = mapped_column(Integer)
    stock_type: Mapped[str] = mapped_column(String(32))
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    consumed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
