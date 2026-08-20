from __future__ import annotations

from html import escape

from app.admin.analytics import PER_PAGE, AdminAnalytics, period_since
from app.admin.texts import ADMIN, ta
from app.db.models import Transaction, User
from app.domain.rolls import has_unlimited
from app.payments.packages import PACKAGE_ORDER, get_package
from app.ui.screens import fmt_dt


def display_name(user: User) -> str:
    if user.username:
        return f"@{escape(user.username)}"
    return f"id {user.id}"


def pkg_title(lang: str, code: str) -> str:
    key = f"pkg_{code}"
    pack = ADMIN.get(lang) or ADMIN["ru"]
    return pack.get(key) or ADMIN["ru"].get(key) or code


async def home_text(analytics: AdminAnalytics, lang: str) -> str:
    data = await analytics.dashboard()
    return f"{ta(lang, 'home_title')}\n\n{ta(lang, 'home_body', **data)}"


async def users_screen(
    analytics: AdminAnalytics,
    lang: str,
    segment: str,
    page: int,
) -> tuple[str, list[User], int, int]:
    users, total = await analytics.list_users(segment, page)
    pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
    page = max(0, min(page, pages - 1))
    head = ta(
        lang,
        "users_title",
        segment=ta(lang, f"seg_{segment}"),
        page=page + 1,
        pages=pages,
        total=total,
    )
    if not users:
        return f"{head}\n\n{ta(lang, 'users_empty')}", users, page, pages
    lines: list[str] = []
    for user in users:
        mark_key = await analytics.mark_status(user)
        lines.append(
            ta(
                lang,
                "users_line",
                mark=ta(lang, f"mark_{mark_key}"),
                name=display_name(user),
                cell=user.current_cell,
                when=fmt_dt(user.last_active_at, lang),
            )
        )
    return f"{head}\n\n" + "\n".join(lines), users, page, pages


async def user_card_text(analytics: AdminAnalytics, lang: str, user: User) -> str:
    tx_count, tx_stars = await analytics.user_payment_totals(user.id)
    payments = await analytics.user_payments(user.id)
    if payments:
        tx_lines = "\n".join(
            ta(
                lang,
                "user_tx_line",
                when=fmt_dt(row.created_at, lang),
                pkg=pkg_title(lang, row.package_code),
                stars=row.amount_stars,
            )
            for row in payments
        )
    else:
        tx_lines = ta(lang, "user_tx_empty")
    if has_unlimited(user):
        unlimited = fmt_dt(user.unlimited_until, lang)
    else:
        unlimited = "—"
    return ta(
        lang,
        "user_card",
        name=display_name(user),
        uid=user.id,
        created=fmt_dt(user.created_at, lang),
        active=fmt_dt(user.last_active_at, lang),
        roll=fmt_dt(user.last_roll_at, lang),
        cell=user.current_cell,
        entered=ta(lang, "yes" if user.entered_game else "no"),
        free=user.free_rolls_left,
        paid=user.paid_rolls_balance,
        unlimited=unlimited,
        paths=user.paths_completed,
        language=user.language,
        blocked=ta(lang, "yes" if user.is_blocked else "no"),
        tx_count=tx_count,
        tx_stars=tx_stars,
        tx_lines=tx_lines,
    )


async def payments_text(analytics: AdminAnalytics, lang: str, period: str) -> str:
    from app.config import get_settings

    since = period_since(period, get_settings().timezone)
    stars = await analytics.stars_sum(since)
    count = await analytics.payments_count(since)
    title = f"{ta(lang, 'pay_title', period=ta(lang, f'period_{period}'))}"
    if count == 0:
        return f"{title}\n\n{ta(lang, 'pay_empty')}"
    breakdown_rows = await analytics.package_breakdown(since)
    breakdown = "\n".join(
        ta(
            lang,
            "pay_pack_line",
            pkg=pkg_title(lang, code),
            count=cnt,
            stars=pack_stars,
        )
        for code, cnt, pack_stars in breakdown_rows
    ) or "—"
    recent_rows = await analytics.recent_payments(since)
    recent = "\n".join(_pay_tx_line(lang, tx, username) for tx, username in recent_rows) or "—"
    return f"{title}\n\n" + ta(
        lang,
        "pay_body",
        stars=stars,
        count=count,
        breakdown=breakdown,
        recent=recent,
    )


def _pay_tx_line(lang: str, tx: Transaction, username: str | None) -> str:
    who = f"@{escape(username)}" if username else f"id {tx.user_id}"
    return ta(
        lang,
        "pay_tx_line",
        when=fmt_dt(tx.created_at, lang),
        who=who,
        pkg=pkg_title(lang, tx.package_code),
        stars=tx.amount_stars,
    )


def prices_text(lang: str) -> str:
    lines = []
    for code in PACKAGE_ORDER:
        pkg = get_package(code)
        if pkg is None:
            continue
        lines.append(ta(lang, "price_line", title=pkg_title(lang, code), stars=pkg.stars))
    return f"{ta(lang, 'prices_title')}\n\n{ta(lang, 'prices_body', lines=chr(10).join(lines))}"
