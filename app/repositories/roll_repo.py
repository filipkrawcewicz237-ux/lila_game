from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import RollHistory


class RollRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self,
        user_id: int,
        cell_before: int,
        dice_value: int,
        cell_after: int,
    ) -> RollHistory:
        row = RollHistory(
            user_id=user_id,
            cell_before=cell_before,
            dice_value=dice_value,
            cell_after=cell_after,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def latest(self, user_id: int, limit: int = 5) -> list[RollHistory]:
        stmt = (
            select(RollHistory)
            .where(RollHistory.user_id == user_id)
            .order_by(RollHistory.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def delete_for_user(self, user_id: int) -> None:
        await self.session.execute(delete(RollHistory).where(RollHistory.user_id == user_id))
