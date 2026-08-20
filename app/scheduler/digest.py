from datetime import datetime, timezone

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.admin.analytics import AdminAnalytics
from app.admin.keyboards import home_kb
from app.admin.texts import ta
from app.admin.views import home_text
from app.config import Settings
from app.db.models import User


async def send_admin_digest(
    bot: Bot,
    session_factory: async_sessionmaker[AsyncSession],
    settings: Settings,
) -> None:
    async with session_factory() as session:
        analytics = AdminAnalytics(session)
        for admin_id in settings.admin_id_list:
            admin = await session.get(User, admin_id)
            lang = admin.language if admin is not None else "ru"
            text = ta(lang, "digest_prefix") + await home_text(analytics, lang)
            try:
                await bot.send_message(admin_id, text, reply_markup=home_kb(lang))
            except TelegramForbiddenError:
                logger.warning("admin digest blocked admin={}", admin_id)
            except Exception:
                logger.exception("admin digest failed admin={}", admin_id)
        logger.info("admin digest sent at {}", datetime.now(timezone.utc).isoformat())

