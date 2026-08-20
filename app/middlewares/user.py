from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TgUser
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.repositories.user_repo import UserRepository


class UserMiddleware(BaseMiddleware):
    """Вешается на Update: в event приходит Update, а не Message.
    Telegram-пользователя берём из data['event_from_user'] (UserContextMiddleware).
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        session: AsyncSession | None = data.get("session")
        tg_user: TgUser | None = data.get("event_from_user")
        if session is not None and tg_user is not None and not tg_user.is_bot:
            settings = get_settings()
            repo = UserRepository(session)
            user = await repo.get_or_create(
                tg_user.id,
                tg_user.username,
                free_rolls_default=settings.free_rolls_default,
                reminder_hour=settings.default_reminder_hour,
                refill_days=settings.free_rolls_refill_days,
            )
            UserRepository.touch_active(user)
            if user.is_blocked:
                user.is_blocked = False
            data["user"] = user
        return await handler(event, data)
