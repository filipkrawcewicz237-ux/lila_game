from datetime import datetime, timedelta, timezone

from app.db.models import User
from app.domain.access import is_admin


class NoRollsLeftError(Exception):
    pass


def has_unlimited(user: User, now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    return user.unlimited_until is not None and user.unlimited_until > now


def is_awaiting_entry(user: User) -> bool:
    return not user.entered_game


def can_roll(user: User, now: datetime | None = None) -> bool:
    if is_admin(user.id) or is_awaiting_entry(user):
        return True
    return user.free_rolls_left > 0 or user.paid_rolls_balance > 0 or has_unlimited(user, now)


def consume_roll(user: User, now: datetime | None = None) -> str:
    """Списывает бросок: free → paid → unlimited. Вход до шестёрки не тратит броски.
    Админы из ADMIN_IDS броски не тратят."""
    if is_awaiting_entry(user):
        return "entry"
    if is_admin(user.id):
        return "admin"
    if user.free_rolls_left > 0:
        user.free_rolls_left -= 1
        return "free"
    if user.paid_rolls_balance > 0:
        user.paid_rolls_balance -= 1
        return "paid"
    if has_unlimited(user, now):
        return "unlimited"
    raise NoRollsLeftError


def maybe_refill_free_rolls(
    user: User,
    *,
    amount: int,
    period_days: int,
    now: datetime | None = None,
) -> bool:
    now = now or datetime.now(timezone.utc)
    last = user.last_free_refill_at
    if last is None:
        user.last_free_refill_at = now
        return False
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    if now - last < timedelta(days=period_days):
        return False
    user.free_rolls_left = amount
    user.last_free_refill_at = now
    return True


def next_free_refill_at(user: User, period_days: int) -> datetime | None:
    last = user.last_free_refill_at
    if last is None:
        return None
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    return last + timedelta(days=period_days)
