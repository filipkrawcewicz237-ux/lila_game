from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from app.db.models import Transaction, User
from app.domain.rolls import has_unlimited


def _iso(value: datetime | None) -> str:
    if value is None:
        return ""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat()


def users_csv(rows: list[User]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "id",
            "username",
            "created_at",
            "last_active_at",
            "last_roll_at",
            "current_cell",
            "entered_game",
            "free_rolls_left",
            "paid_rolls_balance",
            "unlimited_until",
            "has_unlimited",
            "paths_completed",
            "language",
            "is_blocked",
        ]
    )
    for user in rows:
        writer.writerow(
            [
                user.id,
                user.username or "",
                _iso(user.created_at),
                _iso(user.last_active_at),
                _iso(user.last_roll_at),
                user.current_cell,
                int(user.entered_game),
                user.free_rolls_left,
                user.paid_rolls_balance,
                _iso(user.unlimited_until),
                int(has_unlimited(user)),
                user.paths_completed,
                user.language,
                int(user.is_blocked),
            ]
        )
    return buf.getvalue().encode("utf-8-sig")


def payments_csv(rows: list[Transaction]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "id",
            "user_id",
            "package_code",
            "amount_stars",
            "telegram_payment_charge_id",
            "status",
            "created_at",
        ]
    )
    for row in rows:
        writer.writerow(
            [
                row.id,
                row.user_id,
                row.package_code,
                row.amount_stars,
                row.telegram_payment_charge_id,
                row.status,
                _iso(row.created_at),
            ]
        )
    return buf.getvalue().encode("utf-8-sig")
