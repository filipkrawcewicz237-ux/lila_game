from __future__ import annotations

import asyncio

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.ui.keyboards import main_menu_kb

DELAY_SEC = 0.05
CAPTION_LIMIT = 1024


async def run_broadcast(
    bot: Bot,
    session: AsyncSession,
    recipients: list[tuple[int, str]],
    text: str,
    photo_id: str | None = None,
) -> tuple[int, int, int]:
    ok = blocked = errors = 0
    body = (text or "").strip()
    caption = body if body and len(body) <= CAPTION_LIMIT else None
    leftover = body if photo_id and body and caption is None else None
    for index, (user_id, lang) in enumerate(recipients, start=1):
        markup = main_menu_kb(lang or "ru")
        try:
            if photo_id:
                await bot.send_photo(
                    chat_id=user_id,
                    photo=photo_id,
                    caption=caption,
                    reply_markup=None if leftover else markup,
                )
                if leftover:
                    await bot.send_message(
                        chat_id=user_id,
                        text=leftover,
                        reply_markup=markup,
                    )
            else:
                await bot.send_message(
                    chat_id=user_id,
                    text=body,
                    reply_markup=markup,
                )
            ok += 1
        except TelegramForbiddenError:
            user = await session.get(User, user_id)
            if user is not None:
                user.is_blocked = True
            blocked += 1
        except TelegramBadRequest as exc:
            lowered = str(exc).lower()
            if "chat not found" in lowered or "bot was blocked" in lowered:
                user = await session.get(User, user_id)
                if user is not None:
                    user.is_blocked = True
                blocked += 1
            else:
                logger.warning("broadcast failed user={}: {}", user_id, exc)
                errors += 1
        except Exception:
            logger.exception("broadcast failed user={}", user_id)
            errors += 1
        if index % 20 == 0:
            await session.commit()
        await asyncio.sleep(DELAY_SEC)
    await session.commit()
    logger.info("broadcast done ok={} blocked={} errors={}", ok, blocked, errors)
    return ok, blocked, errors
