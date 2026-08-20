from datetime import datetime, timezone

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.domain.rolls import maybe_refill_free_rolls


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    async def get_or_create(
        self,
        user_id: int,
        username: str | None,
        *,
        free_rolls_default: int = 3,
        reminder_hour: int = 10,
        refill_days: int = 7,
    ) -> User:
        user = await self.get(user_id)
        now = datetime.now(timezone.utc)
        if user is None:
            user = User(
                id=user_id,
                username=username,
                free_rolls_left=free_rolls_default,
                reminder_hour=reminder_hour,
                last_free_refill_at=now,
            )
            self.session.add(user)
            await self.session.flush()
            return user
        if username and user.username != username:
            user.username = username
        maybe_refill_free_rolls(
            user,
            amount=free_rolls_default,
            period_days=refill_days,
            now=now,
        )
        return user

    async def count(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(User))
        return int(result.scalar_one())

    async def list_for_reminders(
        self,
        hour: int,
        activity_cutoff: datetime,
        today_start: datetime,
    ) -> list[User]:
        stmt = select(User).where(
            User.reminders_enabled.is_(True),
            User.is_blocked.is_(False),
            User.reminder_hour == hour,
            or_(User.last_reminder_at.is_(None), User.last_reminder_at < today_start),
            or_(
                and_(User.last_roll_at.is_(None), User.created_at < activity_cutoff),
                User.last_roll_at < activity_cutoff,
            ),
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    def touch_active(user: User) -> None:
        user.last_active_at = datetime.now(timezone.utc)

    @staticmethod
    def touch_roll(user: User) -> None:
        now = datetime.now(timezone.utc)
        user.last_roll_at = now
        user.last_active_at = now
