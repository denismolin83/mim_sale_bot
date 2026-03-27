"""Telegram bot runner."""

from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from app.bot.handlers import router
from app.core.config import settings


logger = logging.getLogger(__name__)


async def run_bot() -> None:
    """Start long-polling loop for admin bot."""
    session = AiohttpSession(proxy=settings.telegram_proxy_url) if settings.telegram_proxy_url else None
    bot = Bot(token=settings.telegram_bot_token, session=session)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    logger.info("starting bot polling")
    await dispatcher.start_polling(bot)


def main() -> None:
    """Sync entrypoint for Docker command."""
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
