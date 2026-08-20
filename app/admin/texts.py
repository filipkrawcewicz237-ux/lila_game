from __future__ import annotations

from typing import Any

ADMIN: dict[str, dict[str, str]] = {
    "ru": {
        "home_title": "📊 <b>Админ-панель</b>",
        "home_body": (
            "Всего пользователей: <b>{total}</b>\n"
            "Новых за сегодня: <b>{new_today}</b>\n"
            "Активных за 24ч / 7д / 30д: <b>{active_24h}</b> / <b>{active_7d}</b> / <b>{active_30d}</b>\n"
            "Не начали играть: <b>{never}</b>\n"
            "Неактивны 7д: <b>{inactive}</b>\n"
            "Застряли на бесплатных: <b>{stuck}</b>\n"
            "Отвалились после оплаты: <b>{churn}</b>\n\n"
            "Доход сегодня / неделя / месяц / всего: "
            "<b>{rev_today}</b> / <b>{rev_week}</b> / <b>{rev_month}</b> / <b>{rev_total}</b> ⭐\n"
            "Платящих: <b>{paying_users}</b> ({paying_percent}%)\n"
            "ARPU: <b>{arpu}</b> ⭐"
        ),
        "btn_users": "👥 Пользователи",
        "btn_payments": "💰 Платежи",
        "btn_prices": "⭐ Цены",
        "btn_broadcast": "📢 Рассылка",
        "btn_csv": "📈 Экспорт CSV",
        "btn_csv_users": "CSV пользователи",
        "btn_csv_tx": "CSV платежи",
        "btn_close": "⬅️ Закрыть",
        "btn_back": "⬅️ Назад",
        "btn_prev": "⬅️",
        "btn_next": "➡️",
        "btn_home": "📊 Сводка",
        "btn_write": "✉️ Написать",
        "seg_all": "Все",
        "seg_active": "Активные",
        "seg_inactive": "Неактивные",
        "seg_never": "Не начали",
        "seg_stuck": "Застряли",
        "seg_paying": "Платящие",
        "seg_churn": "Отвалились",
        "users_title": "👥 <b>Пользователи</b> · {segment}\nстр. {page}/{pages} · всего {total}",
        "users_empty": "В этом сегменте пока никого нет.",
        "users_line": "{mark} {name} · кл. {cell} · {when}",
        "mark_active": "🟢",
        "mark_inactive": "⚪️",
        "mark_never": "🔴",
        "user_card": (
            "👤 <b>{name}</b>\n"
            "id: <code>{uid}</code>\n"
            "Регистрация: {created}\n"
            "Активность: {active}\n"
            "Последний бросок: {roll}\n"
            "Клетка: <b>{cell}</b> · вошёл: {entered}\n"
            "Броски: free {free} / paid {paid}\n"
            "Безлимит: {unlimited}\n"
            "Кругов: {paths}\n"
            "Язык: {language}\n"
            "Заблокировал бота: {blocked}\n\n"
            "Платежей: <b>{tx_count}</b> на <b>{tx_stars}</b> ⭐\n"
            "{tx_lines}"
        ),
        "user_tx_empty": "Оплат пока не было.",
        "user_tx_line": "• {when} · {pkg} · {stars} ⭐",
        "yes": "да",
        "no": "нет",
        "pay_title": "💰 <b>Платежи</b> · {period}",
        "pay_body": (
            "Сумма: <b>{stars}</b> ⭐ · операций: <b>{count}</b>\n\n"
            "<b>По пакетам</b>\n{breakdown}\n\n"
            "<b>Последние</b>\n{recent}"
        ),
        "pay_empty": "Платежей за этот период нет.",
        "pay_pack_line": "• {pkg}: {count} шт. · {stars} ⭐",
        "pay_tx_line": "• {when} · {who} · {pkg} · {stars} ⭐",
        "period_today": "сегодня",
        "period_week": "неделя",
        "period_month": "месяц",
        "period_all": "всё время",
        "btn_today": "Сегодня",
        "btn_week": "Неделя",
        "btn_month": "Месяц",
        "btn_all": "Всё",
        "prices_title": "⭐ <b>Цены пакетов</b>",
        "prices_body": (
            "Текущие цены в Telegram Stars. Нажми пакет и пришли новое целое число.\n\n"
            "{lines}"
        ),
        "price_line": "• {title}: <b>{stars}</b> ⭐",
        "price_ask": (
            "Новая цена для <b>{title}</b> (сейчас {stars} ⭐).\n"
            "Пришли целое число от 1 до 100000."
        ),
        "price_bad": "Нужно целое число от 1 до 100000.",
        "price_ok": "Цена «{title}» обновлена: {stars} ⭐. В магазине сразу новая сумма.",
        "pkg_rolls_5": "5 бросков",
        "pkg_rolls_15": "15 бросков",
        "pkg_unlimited_30d": "Безлимит 30 дней",
        "bc_title": "📢 <b>Рассылка</b>",
        "bc_pick": "Кому отправить? Заблокировавшие бота пропускаются.",
        "bc_ask": (
            "Сегмент: <b>{segment}</b> · получателей: <b>{count}</b>\n\n"
            "Пришли текст одним сообщением — или фото с подписью.\n"
            "Можно простой HTML: <code>&lt;b&gt;</code>, <code>&lt;i&gt;</code>."
        ),
        "bc_none": "В сегменте «{segment}» сейчас некому слать.",
        "bc_confirm": "Отправить это {count} пользователям?",
        "bc_photo_only": "Без текста, только картинка.",
        "btn_bc_yes": "Отправить",
        "btn_bc_no": "Отмена",
        "bc_started": "Рассылка пошла…",
        "bc_done": "Готово.\nОтправлено: <b>{ok}</b>\nЗаблокировали бота: <b>{blocked}</b>\nОшибок: <b>{errors}</b>",
        "bc_cancel": "Рассылка отменена.",
        "csv_users_name": "lila_users.csv",
        "csv_tx_name": "lila_payments.csv",
        "closed": "Панель закрыта.",
        "digest_prefix": "📬 <b>Ежедневная сводка</b>\n\n",
    },
    "en": {
        "home_title": "📊 <b>Admin panel</b>",
        "home_body": (
            "Users total: <b>{total}</b>\n"
            "New today: <b>{new_today}</b>\n"
            "Active 24h / 7d / 30d: <b>{active_24h}</b> / <b>{active_7d}</b> / <b>{active_30d}</b>\n"
            "Never started: <b>{never}</b>\n"
            "Inactive 7d: <b>{inactive}</b>\n"
            "Stuck on free rolls: <b>{stuck}</b>\n"
            "Churned after paying: <b>{churn}</b>\n\n"
            "Revenue today / week / month / all: "
            "<b>{rev_today}</b> / <b>{rev_week}</b> / <b>{rev_month}</b> / <b>{rev_total}</b> ⭐\n"
            "Paying users: <b>{paying_users}</b> ({paying_percent}%)\n"
            "ARPU: <b>{arpu}</b> ⭐"
        ),
        "btn_users": "👥 Users",
        "btn_payments": "💰 Payments",
        "btn_prices": "⭐ Prices",
        "btn_broadcast": "📢 Broadcast",
        "btn_csv": "📈 Export CSV",
        "btn_csv_users": "CSV users",
        "btn_csv_tx": "CSV payments",
        "btn_close": "⬅️ Close",
        "btn_back": "⬅️ Back",
        "btn_prev": "⬅️",
        "btn_next": "➡️",
        "btn_home": "📊 Overview",
        "btn_write": "✉️ Message",
        "seg_all": "All",
        "seg_active": "Active",
        "seg_inactive": "Inactive",
        "seg_never": "Never started",
        "seg_stuck": "Stuck",
        "seg_paying": "Paying",
        "seg_churn": "Churned",
        "users_title": "👥 <b>Users</b> · {segment}\npage {page}/{pages} · total {total}",
        "users_empty": "Nobody in this segment yet.",
        "users_line": "{mark} {name} · cell {cell} · {when}",
        "mark_active": "🟢",
        "mark_inactive": "⚪️",
        "mark_never": "🔴",
        "user_card": (
            "👤 <b>{name}</b>\n"
            "id: <code>{uid}</code>\n"
            "Joined: {created}\n"
            "Last active: {active}\n"
            "Last roll: {roll}\n"
            "Cell: <b>{cell}</b> · entered: {entered}\n"
            "Rolls: free {free} / paid {paid}\n"
            "Unlimited: {unlimited}\n"
            "Circles: {paths}\n"
            "Language: {language}\n"
            "Blocked the bot: {blocked}\n\n"
            "Payments: <b>{tx_count}</b> for <b>{tx_stars}</b> ⭐\n"
            "{tx_lines}"
        ),
        "user_tx_empty": "No payments yet.",
        "user_tx_line": "• {when} · {pkg} · {stars} ⭐",
        "yes": "yes",
        "no": "no",
        "pay_title": "💰 <b>Payments</b> · {period}",
        "pay_body": (
            "Total: <b>{stars}</b> ⭐ · orders: <b>{count}</b>\n\n"
            "<b>By pack</b>\n{breakdown}\n\n"
            "<b>Recent</b>\n{recent}"
        ),
        "pay_empty": "No payments in this period.",
        "pay_pack_line": "• {pkg}: {count} · {stars} ⭐",
        "pay_tx_line": "• {when} · {who} · {pkg} · {stars} ⭐",
        "period_today": "today",
        "period_week": "week",
        "period_month": "month",
        "period_all": "all time",
        "btn_today": "Today",
        "btn_week": "Week",
        "btn_month": "Month",
        "btn_all": "All",
        "prices_title": "⭐ <b>Pack prices</b>",
        "prices_body": (
            "Current Telegram Stars prices. Tap a pack, then send a new integer.\n\n"
            "{lines}"
        ),
        "price_line": "• {title}: <b>{stars}</b> ⭐",
        "price_ask": (
            "New price for <b>{title}</b> (now {stars} ⭐).\n"
            "Send an integer from 1 to 100000."
        ),
        "price_bad": "Need an integer from 1 to 100000.",
        "price_ok": "Price for “{title}” is now {stars} ⭐. The shop uses it immediately.",
        "pkg_rolls_5": "5 rolls",
        "pkg_rolls_15": "15 rolls",
        "pkg_unlimited_30d": "Unlimited 30 days",
        "bc_title": "📢 <b>Broadcast</b>",
        "bc_pick": "Who should get it? Users who blocked the bot are skipped.",
        "bc_ask": (
            "Segment: <b>{segment}</b> · recipients: <b>{count}</b>\n\n"
            "Send text in one message — or a photo with a caption.\n"
            "Simple HTML is ok: <code>&lt;b&gt;</code>, <code>&lt;i&gt;</code>."
        ),
        "bc_none": "Segment “{segment}” is empty right now.",
        "bc_confirm": "Send this to {count} users?",
        "bc_photo_only": "No text, photo only.",
        "btn_bc_yes": "Send",
        "btn_bc_no": "Cancel",
        "bc_started": "Broadcast started…",
        "bc_done": "Done.\nSent: <b>{ok}</b>\nBlocked the bot: <b>{blocked}</b>\nErrors: <b>{errors}</b>",
        "bc_cancel": "Broadcast cancelled.",
        "csv_users_name": "lila_users.csv",
        "csv_tx_name": "lila_payments.csv",
        "closed": "Panel closed.",
        "digest_prefix": "📬 <b>Daily digest</b>\n\n",
    },
}

SEGMENTS = ("all", "active", "inactive", "never", "stuck", "paying", "churn")
PERIODS = ("today", "week", "month", "all")


def ta(lang: str, key: str, **kwargs: Any) -> str:
    pack = ADMIN.get(lang) or ADMIN["ru"]
    template = pack.get(key) or ADMIN["ru"][key]
    if kwargs:
        return template.format(**kwargs)
    return template
