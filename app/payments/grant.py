from datetime import datetime, timedelta, timezone

from app.db.models import User
from app.payments.base import Package


def grant_package(user: User, package: Package, now: datetime | None = None) -> None:
    now = now or datetime.now(timezone.utc)
    if package.rolls:
        user.paid_rolls_balance += package.rolls
    if package.unlimited_days:
        base = user.unlimited_until if user.unlimited_until and user.unlimited_until > now else now
        user.unlimited_until = base + timedelta(days=package.unlimited_days)
