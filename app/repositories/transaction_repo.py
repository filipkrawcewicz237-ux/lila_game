from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Transaction

PAID_STATUS = "paid"


class TransactionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_charge_id(self, charge_id: str) -> Transaction | None:
        stmt = select(Transaction).where(Transaction.telegram_payment_charge_id == charge_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_paid(
        self,
        user_id: int,
        package_code: str,
        amount_stars: int,
        charge_id: str,
    ) -> Transaction | None:
        """Создаёт запись об оплате. None — платёж уже обработан (идемпотентность)."""
        existing = await self.get_by_charge_id(charge_id)
        if existing is not None:
            return None
        row = Transaction(
            user_id=user_id,
            package_code=package_code,
            amount_stars=amount_stars,
            telegram_payment_charge_id=charge_id,
            status=PAID_STATUS,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def stars_sum(self, since: datetime | None = None) -> int:
        stmt = select(func.coalesce(func.sum(Transaction.amount_stars), 0)).where(
            Transaction.status == PAID_STATUS
        )
        if since is not None:
            stmt = stmt.where(Transaction.created_at >= since)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())
