"""ARQ tasks for catalog synchronization and notifications."""

from __future__ import annotations

import logging
import secrets
from datetime import UTC, datetime

from aiogram import Bot
from arq import cron
from arq.connections import RedisSettings

from app.core.config import settings
from app.db.models import IngestRun, IngestStatus, OrderIntent
from app.db.session import SessionLocal
from app.repositories.commodity import get_unsent_events, upsert_and_collect_events
from app.services.mim_catalog import download_catalog, parse_and_filter_catalog
from app.services.notify import send_event


logger = logging.getLogger(__name__)


async def sync_catalog(_: dict) -> None:
    """Download catalog, update DB state, and create notification events."""
    async with SessionLocal() as session:
        run = IngestRun(status=IngestStatus.started)
        session.add(run)
        await session.flush()
        run_id = run.id
        await session.commit()

    try:
        payload, last_modified = await download_catalog()
        parsed = parse_and_filter_catalog(payload)
        async with SessionLocal() as session:
            run = await session.get(IngestRun, run_id)
            assert run is not None
            run.source_last_modified = last_modified
            events = await upsert_and_collect_events(session, parsed.aggregates)
            run.status = IngestStatus.success
            run.processed_rows = parsed.processed_rows
            run.changed_rows = len(events)
            run.finished_at = datetime.now(UTC)
            for event in events:
                token = secrets.token_urlsafe(8)
                session.add(
                    OrderIntent(
                        token=token,
                        nncommodif=event.nncommodif,
                        territory_id=settings.mim_order_territory_id,
                        stock_type=settings.mim_order_stock_type,
                        quantity=1,
                    )
                )
            await session.commit()
    except Exception as exc:
        async with SessionLocal() as session:
            run = await session.get(IngestRun, run_id)
            if run is not None:
                run.status = IngestStatus.failed
                run.error_message = str(exc)
                run.finished_at = datetime.now(UTC)
                await session.commit()
        raise


async def send_notifications(_: dict) -> None:
    """Send queued notification events to Telegram admin."""
    bot = Bot(token=settings.telegram_bot_token)
    async with SessionLocal() as session:
        events = await get_unsent_events(session)
        for event in events:
            await send_event(bot, event, session=session)
        await session.commit()
    await bot.session.close()


class WorkerSettings:
    """ARQ worker bootstrap configuration."""

    redis_settings = RedisSettings(host=settings.redis_host, port=settings.redis_port, database=settings.redis_db)
    functions = [sync_catalog, send_notifications]
    cron_jobs = [
        cron(sync_catalog, hour={x % 24 for x in range(0, 24, max(1, settings.sync_every_hours))}),
        cron(send_notifications, minute={0, 15, 30, 45}),
    ]
