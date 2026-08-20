from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import exists, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.config import get_settings
from app.db.models import RollHistory, Transaction, User
from app.payments.packages import PACKAGE_ORDER
from app.repositories.transaction_repo import PAID_STATUS

PER_PAGE = 10
ACTIVE_ROLL_DAYS = 7
CHURN_DAYS = 14
STUCK_IDLE_HOURS = 24


def _now() -> datetime:
    return datetime.now(timezone.utc)


def day_start_utc(tz_name: str) -> datetime:
    tz = ZoneInfo(tz_name)
    local = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    return local.astimezone(timezone.utc)


def period_since(period: str, tz_name: str) -> datetime | None:
    if period == "all":
        return None
    if period == "today":
        return day_start_utc(tz_name)
    now = _now()
    if period == "week":
        return now - timedelta(days=7)
    if period == "month":
        return now - timedelta(days=30)
    return None


def _has_roll_since(cutoff: datetime):
    return exists().where(
        RollHistory.user_id == User.id,
        RollHistory.created_at >= cutoff,
    )


def _has_any_roll():
    return exists().where(RollHistory.user_id == User.id)


def _is_paying():
    return exists().where(
        Transaction.user_id == User.id,
        Transaction.status == PAID_STATUS,
    )


def apply_segment(stmt: Select, segment: str) -> Select:
    now = _now()
    if segment == "active":
        return stmt.where(_has_roll_since(now - timedelta(days=ACTIVE_ROLL_DAYS)))
    if segment == "inactive":
        return stmt.where(
            _has_any_roll(),
            ~_has_roll_since(now - timedelta(days=ACTIVE_ROLL_DAYS)),
        )
    if segment == "never":
        return stmt.where(~_has_any_roll())
    if segment == "stuck":
        admins = get_settings().admin_id_list
        stmt = stmt.where(
            User.free_rolls_left == 0,
            User.paid_rolls_balance == 0,
            or_(User.unlimited_until.is_(None), User.unlimited_until <= now),
            User.last_roll_at.is_not(None),
            User.last_roll_at < now - timedelta(hours=STUCK_IDLE_HOURS),
        )
        if admins:
            stmt = stmt.where(User.id.notin_(admins))
        return stmt
    if segment == "paying":
        return stmt.where(_is_paying())
    if segment == "churn":
        return stmt.where(
            _is_paying(),
            ~_has_roll_since(now - timedelta(days=CHURN_DAYS)),
        )
    return stmt


class AdminAnalytics:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def _count(self, stmt: Select) -> int:
        result = await self.session.execute(stmt)
        return int(result.scalar_one() or 0)

    async def users_total(self) -> int:
        return await self._count(select(func.count()).select_from(User))

    async def segment_count(self, segment: str, *, exclude_blocked: bool = False) -> int:
        stmt = select(func.count()).select_from(User)
        stmt = apply_segment(stmt, segment)
        if exclude_blocked:
            stmt = stmt.where(User.is_blocked.is_(False))
        return await self._count(stmt)

    async def active_since(self, cutoff: datetime) -> int:
        stmt = select(func.count()).select_from(User).where(
            User.last_active_at.is_not(None),
            User.last_active_at >= cutoff,
        )
        return await self._count(stmt)

    async def new_since(self, cutoff: datetime) -> int:
        stmt = select(func.count()).select_from(User).where(User.created_at >= cutoff)
        return await self._count(stmt)

    async def stars_sum(self, since: datetime | None = None) -> int:
        stmt = select(func.coalesce(func.sum(Transaction.amount_stars), 0)).where(
            Transaction.status == PAID_STATUS
        )
        if since is not None:
            stmt = stmt.where(Transaction.created_at >= since)
        result = await self.session.execute(stmt)
        return int(result.scalar_one() or 0)

    async def payments_count(self, since: datetime | None = None) -> int:
        stmt = select(func.count()).select_from(Transaction).where(
            Transaction.status == PAID_STATUS
        )
        if since is not None:
            stmt = stmt.where(Transaction.created_at >= since)
        return await self._count(stmt)

    async def paying_users(self) -> int:
        stmt = select(func.count(func.distinct(Transaction.user_id))).where(
            Transaction.status == PAID_STATUS
        )
        return await self._count(stmt)

    async def dashboard(self) -> dict[str, int | float]:
        settings = get_settings()
        now = _now()
        today = day_start_utc(settings.timezone)
        total = await self.users_total()
        rev_total = await self.stars_sum()
        paying = await self.paying_users()
        arpu = round(rev_total / total, 1) if total else 0.0
        percent = round(100.0 * paying / total, 1) if total else 0.0
        return {
            "total": total,
            "new_today": await self.new_since(today),
            "active_24h": await self.active_since(now - timedelta(hours=24)),
            "active_7d": await self.active_since(now - timedelta(days=7)),
            "active_30d": await self.active_since(now - timedelta(days=30)),
            "never": await self.segment_count("never"),
            "inactive": await self.segment_count("inactive"),
            "stuck": await self.segment_count("stuck"),
            "churn": await self.segment_count("churn"),
            "rev_today": await self.stars_sum(today),
            "rev_week": await self.stars_sum(now - timedelta(days=7)),
            "rev_month": await self.stars_sum(now - timedelta(days=30)),
            "rev_total": rev_total,
            "paying_users": paying,
            "paying_percent": percent,
            "arpu": arpu,
        }

    async def list_users(self, segment: str, page: int) -> tuple[list[User], int]:
        count = await self.segment_count(segment)
        pages = max(1, (count + PER_PAGE - 1) // PER_PAGE)
        page = max(0, min(page, pages - 1))
        stmt = apply_segment(select(User), segment).order_by(
            User.last_active_at.desc().nullslast(),
            User.created_at.desc(),
        )
        result = await self.session.execute(stmt.offset(page * PER_PAGE).limit(PER_PAGE))
        return list(result.scalars().all()), count

    async def user_ids_for_broadcast(self, segment: str) -> list[tuple[int, str]]:
        stmt = apply_segment(
            select(User.id, User.language).where(User.is_blocked.is_(False)),
            segment,
        )
        result = await self.session.execute(stmt)
        return [(int(row[0]), row[1] or "ru") for row in result.all()]

    async def mark_status(self, user: User, now: datetime | None = None) -> str:
        now = now or _now()
        has_roll = await self.session.scalar(
            select(exists().where(RollHistory.user_id == user.id))
        )
        if not has_roll:
            return "never"
        recent = await self.session.scalar(
            select(
                exists().where(
                    RollHistory.user_id == user.id,
                    RollHistory.created_at >= now - timedelta(days=ACTIVE_ROLL_DAYS),
                )
            )
        )
        return "active" if recent else "inactive"

    async def package_breakdown(
        self, since: datetime | None = None
    ) -> list[tuple[str, int, int]]:
        stmt = (
            select(
                Transaction.package_code,
                func.count(),
                func.coalesce(func.sum(Transaction.amount_stars), 0),
            )
            .where(Transaction.status == PAID_STATUS)
            .group_by(Transaction.package_code)
        )
        if since is not None:
            stmt = stmt.where(Transaction.created_at >= since)
        result = await self.session.execute(stmt)
        raw = {code: (int(cnt), int(stars)) for code, cnt, stars in result.all()}
        lines: list[tuple[str, int, int]] = []
        for code in PACKAGE_ORDER:
            if code in raw:
                lines.append((code, raw[code][0], raw[code][1]))
        for code, values in raw.items():
            if code not in PACKAGE_ORDER:
                lines.append((code, values[0], values[1]))
        return lines

    async def recent_payments(
        self, since: datetime | None = None, limit: int = 12
    ) -> list[tuple[Transaction, str | None]]:
        stmt = (
            select(Transaction, User.username)
            .join(User, User.id == Transaction.user_id)
            .where(Transaction.status == PAID_STATUS)
            .order_by(Transaction.created_at.desc())
            .limit(limit)
        )
        if since is not None:
            stmt = stmt.where(Transaction.created_at >= since)
        result = await self.session.execute(stmt)
        return [(row[0], row[1]) for row in result.all()]

    async def user_payments(self, user_id: int, limit: int = 8) -> list[Transaction]:
        stmt = (
            select(Transaction)
            .where(Transaction.user_id == user_id, Transaction.status == PAID_STATUS)
            .order_by(Transaction.created_at.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def user_payment_totals(self, user_id: int) -> tuple[int, int]:
        stmt = select(
            func.count(),
            func.coalesce(func.sum(Transaction.amount_stars), 0),
        ).where(Transaction.user_id == user_id, Transaction.status == PAID_STATUS)
        result = await self.session.execute(stmt)
        count, stars = result.one()
        return int(count or 0), int(stars or 0)

    async def export_users_rows(self) -> list[User]:
        result = await self.session.execute(select(User).order_by(User.created_at.asc()))
        return list(result.scalars().all())

    async def export_payments_rows(self) -> list[Transaction]:
        result = await self.session.execute(
            select(Transaction).order_by(Transaction.created_at.asc())
        )
        return list(result.scalars().all())
