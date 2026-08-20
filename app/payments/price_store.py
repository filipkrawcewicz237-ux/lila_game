from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import PackagePrice
from app.payments.packages import PACKAGES, set_stars_override


class PackagePriceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def all_map(self) -> dict[str, int]:
        result = await self.session.execute(select(PackagePrice))
        return {row.code: row.stars for row in result.scalars().all()}

    async def upsert(self, code: str, stars: int) -> None:
        row = await self.session.get(PackagePrice, code)
        now = datetime.now(timezone.utc)
        if row is None:
            self.session.add(PackagePrice(code=code, stars=stars, updated_at=now))
        else:
            row.stars = stars
            row.updated_at = now
        await self.session.flush()


async def sync_package_prices(session: AsyncSession) -> dict[str, int]:
    """Создаёт цены по умолчанию, подгружает оверлей в память."""
    repo = PackagePriceRepository(session)
    current = await repo.all_map()
    for code, package in PACKAGES.items():
        if code not in current:
            await repo.upsert(code, package.stars)
            current[code] = package.stars
    set_stars_override(current)
    return current


async def update_package_stars(session: AsyncSession, code: str, stars: int) -> dict[str, int]:
    repo = PackagePriceRepository(session)
    await repo.upsert(code, stars)
    current = await repo.all_map()
    set_stars_override(current)
    return current
