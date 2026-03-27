"""Repository helpers for commodity state and notify events."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommodityState, EventType, NotifyEvent


@dataclass(slots=True)
class CommodityAggregate:
    """Normalized commodity payload from supplier unload."""

    nncommodif: int
    smnfcode: str | None
    modifname: str
    total_rest: int
    price_value: Decimal
    price_field: str
    is_sellout: bool
    is_old_per_name: bool
    territory_id: int | None
    stock_type: str | None


async def upsert_and_collect_events(
    session: AsyncSession,
    aggregates: list[CommodityAggregate],
) -> list[NotifyEvent]:
    """Upsert commodity states and return generated notification events."""
    events: list[NotifyEvent] = []
    for item in aggregates:
        existing = await session.get(CommodityState, item.nncommodif)
        if existing is None:
            existing = CommodityState(
                nncommodif=item.nncommodif,
                smnfcode=item.smnfcode,
                modifname=item.modifname,
                total_rest=item.total_rest,
                price_value=item.price_value,
                price_field=item.price_field,
                is_sellout=item.is_sellout,
                is_old_per_name=item.is_old_per_name,
                territory_id=item.territory_id,
                stock_type=item.stock_type,
            )
            session.add(existing)
            events.append(
                NotifyEvent(
                    event_type=EventType.new_match,
                    nncommodif=item.nncommodif,
                    new_price=item.price_value,
                    new_flags=_flags_as_text(item.is_sellout, item.is_old_per_name),
                    payload=json.dumps({"modifname": item.modifname}, ensure_ascii=False),
                )
            )
            continue

        if existing.price_value > item.price_value:
            events.append(
                NotifyEvent(
                    event_type=EventType.price_drop,
                    nncommodif=item.nncommodif,
                    old_price=Decimal(existing.price_value),
                    new_price=item.price_value,
                    old_flags=_flags_as_text(existing.is_sellout, existing.is_old_per_name),
                    new_flags=_flags_as_text(item.is_sellout, item.is_old_per_name),
                    payload=json.dumps({"modifname": item.modifname}, ensure_ascii=False),
                )
            )
        elif (
            existing.is_sellout != item.is_sellout
            or existing.is_old_per_name != item.is_old_per_name
        ):
            events.append(
                NotifyEvent(
                    event_type=EventType.flags_changed,
                    nncommodif=item.nncommodif,
                    old_price=Decimal(existing.price_value),
                    new_price=item.price_value,
                    old_flags=_flags_as_text(existing.is_sellout, existing.is_old_per_name),
                    new_flags=_flags_as_text(item.is_sellout, item.is_old_per_name),
                    payload=json.dumps({"modifname": item.modifname}, ensure_ascii=False),
                )
            )

        existing.smnfcode = item.smnfcode
        existing.modifname = item.modifname
        existing.total_rest = item.total_rest
        existing.price_value = item.price_value
        existing.price_field = item.price_field
        existing.is_sellout = item.is_sellout
        existing.is_old_per_name = item.is_old_per_name
        existing.territory_id = item.territory_id
        existing.stock_type = item.stock_type

    session.add_all(events)
    await session.flush()
    return events


async def get_unsent_events(session: AsyncSession, limit: int = 100) -> list[NotifyEvent]:
    """Return events that were not delivered to Telegram yet."""
    stmt = (
        select(NotifyEvent)
        .where(NotifyEvent.sent_at.is_(None))
        .order_by(NotifyEvent.created_at.asc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    return list(result.scalars())


def _flags_as_text(is_sellout: bool, is_old_per_name: bool) -> str:
    return f"sellout={int(is_sellout)},old={int(is_old_per_name)}"
