from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from loguru import logger
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.config import Settings
from app.repositories.user_repo import UserRepository
from app.scheduler.digest import send_admin_digest
from app.ui.keyboards import main_menu_kb
from app.ui.texts import t


async def send_due_reminders(
    bot: Bot,
    session_factory: async_sessionmaker[AsyncSession],
    settings: Settings,
) -> None:
    tz = ZoneInfo(settings.timezone)
    now_local = datetime.now(tz)
    now_utc = datetime.now(timezone.utc)
    cutoff = now_utc - timedelta(hours=settings.reminder_after_hours)
    today_start = now_local.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(
        timezone.utc
    )

    async with session_factory() as session:
        users = await UserRepository(session).list_for_reminders(
            hour=now_local.hour,
            activity_cutoff=cutoff,
            today_start=today_start,
        )
        sent = 0
        for user in users:
            try:
                await bot.send_message(
                    chat_id=user.id,
                    text=t(user.language, "reminder_text"),
                    reply_markup=main_menu_kb(user.language),
                )
                user.last_reminder_at = now_utc
                sent += 1
            except Exception:
                logger.warning("reminder failed for user {}", user.id)
        await session.commit()
        if sent:
            logger.info("reminders sent: {}", sent)


def setup_scheduler(
    scheduler: AsyncIOScheduler,
    bot: Bot,
    session_factory: async_sessionmaker[AsyncSession],
    settings: Settings,
) -> None:
    scheduler.add_job(
        send_due_reminders,
        CronTrigger(minute=5, timezone=ZoneInfo(settings.timezone)),
        kwargs={
            "bot": bot,
            "session_factory": session_factory,
            "settings": settings,
        },
        id="lila_reminders",
        replace_existing=True,
    )
    hour = max(0, min(23, settings.admin_digest_hour))
    scheduler.add_job(
        send_admin_digest,
        CronTrigger(hour=hour, minute=0, timezone=ZoneInfo(settings.timezone)),
        kwargs={
            "bot": bot,
            "session_factory": session_factory,
            "settings": settings,
        },
        id="lila_admin_digest",
        replace_existing=True,
    )
