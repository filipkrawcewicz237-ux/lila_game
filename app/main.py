from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeChat, BotCommandScopeDefault, ErrorEvent
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from loguru import logger
from zoneinfo import ZoneInfo

from app.config import get_settings
from app.db.session import create_engine, create_session_factory, init_db
from app.domain.board import Board
from app.handlers import setup_routers
from app.logger import setup_logging
from app.middlewares.db import DbSessionMiddleware
from app.middlewares.user import UserMiddleware
from app.llm.factory import create_llm_provider
from app.payments.price_store import sync_package_prices
from app.payments.stars import StarsPaymentProvider
from app.scheduler.reminders import setup_scheduler


async def on_error(event: ErrorEvent) -> None:
    logger.exception("unhandled error: {}", event.exception)


async def main() -> None:
    setup_logging()
    settings = get_settings()

    engine = create_engine(settings)
    session_factory = create_session_factory(engine)
    await init_db(engine)
    async with session_factory() as session:
        await sync_package_prices(session)
        await session.commit()

    board = Board.load()
    payments = StarsPaymentProvider()
    llm = create_llm_provider(settings)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.workflow_data.update({"board": board, "payments": payments, "llm": llm})
    dp.update.outer_middleware(DbSessionMiddleware(session_factory))
    dp.update.outer_middleware(UserMiddleware())
    dp.include_router(setup_routers())
    dp.error.register(on_error)

    await bot.set_my_commands(
        [BotCommand(command="start", description="Главное меню")],
        scope=BotCommandScopeDefault(),
    )
    for admin_id in settings.admin_id_list:
        try:
            await bot.set_my_commands(
                [
                    BotCommand(command="start", description="Главное меню"),
                    BotCommand(command="admin", description="Админ-панель"),
                ],
                scope=BotCommandScopeChat(chat_id=admin_id),
            )
        except Exception:
            logger.warning("cannot set admin commands for {}", admin_id)

    scheduler = AsyncIOScheduler(timezone=ZoneInfo(settings.timezone))
    setup_scheduler(scheduler, bot, session_factory, settings)
    scheduler.start()

    logger.info("Leela bot starting")
    await bot.delete_webhook(drop_pending_updates=True)
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()
        await engine.dispose()
        logger.info("Leela bot stopped")
