"""Telegram notification service."""

from __future__ import annotations

import json
from datetime import UTC, datetime

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import NotifyEvent


def build_event_message(event: NotifyEvent) -> str:
    """Format event payload into human-readable Telegram text."""
    payload = json.loads(event.payload) if event.payload else {}
    modifname = payload.get("modifname", "unknown")
    return (
        f"Событие: {event.event_type.value}\n"
        f"RN: {event.nncommodif}\n"
        f"Наименование: {modifname}\n"
        f"Старая цена: {event.old_price}\n"
        f"Новая цена: {event.new_price}\n"
        f"Флаги: {event.new_flags}"
    )


async def send_event(bot: Bot, event: NotifyEvent, session: AsyncSession) -> None:
    """Send notification and mark event as delivered."""
    await bot.send_message(chat_id=settings.telegram_admin_chat_id, text=build_event_message(event))
    event.sent_at = datetime.now(UTC)
    session.add(event)
