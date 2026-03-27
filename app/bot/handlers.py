"""Aiogram handlers for admin-only order flow."""

from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.db.models import OrderIntent
from app.services.mim_orders import MimOrdersClient


router = Router()
logger = logging.getLogger(__name__)


@router.message(F.chat.id == settings.telegram_admin_chat_id)
async def admin_echo(message: Message) -> None:
    """Confirm that bot works and accepts admin commands only."""
    await message.answer("Бот активен. Используйте кнопки заказа из уведомлений.")


@router.callback_query(F.data.startswith("order:"))
async def place_order_callback(query: CallbackQuery) -> None:
    """Create one-item order in MIM by callback token."""
    if not query.message:
        return

    token = query.data.split(":", maxsplit=1)[1]
    async with SessionLocal() as session:
        stmt = select(OrderIntent).where(OrderIntent.token == token, OrderIntent.consumed.is_(False))
        result = await session.execute(stmt)
        intent = result.scalar_one_or_none()
        if intent is None:
            await query.answer("Токен устарел или не найден", show_alert=True)
            return

        client = MimOrdersClient()
        order_result = await client.create_single_item_order(
            goods_id=intent.nncommodif,
            territory_id=intent.territory_id,
            stock_type=intent.stock_type,
            quantity=intent.quantity,
        )
        intent.consumed = True
        session.add(intent)
        await session.commit()
    await query.message.answer(f"Заказ создан: #{order_result.order_id} для RN {order_result.goods_id}")
    await query.answer("Готово")
