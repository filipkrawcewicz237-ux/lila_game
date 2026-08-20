from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.admin.texts import SEGMENTS, ta
from app.payments.packages import PACKAGE_ORDER
from app.ui.callbacks import AdminCB


def _btn(text: str, a: str, v: str = "-", n: int = 0) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=AdminCB(a=a, v=v, n=n).pack())


def home_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(_btn(ta(lang, "btn_users"), "u", "all"))
    b.row(_btn(ta(lang, "btn_payments"), "p", "week"))
    b.row(_btn(ta(lang, "btn_prices"), "pr"))
    b.row(_btn(ta(lang, "btn_broadcast"), "bc"))
    b.row(_btn(ta(lang, "btn_csv"), "csv"))
    b.row(_btn(ta(lang, "btn_close"), "x"))
    return b.as_markup()


def users_kb(
    lang: str,
    segment: str,
    page: int,
    pages: int,
    users: list,
) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    pair: list[InlineKeyboardButton] = []
    for code in SEGMENTS:
        label = ta(lang, f"seg_{code}")
        if code == segment:
            label = f"· {label} ·"
        pair.append(_btn(label, "u", code, 0))
        if len(pair) == 2:
            b.row(*pair)
            pair = []
    if pair:
        b.row(*pair)
    for user in users:
        name = f"@{user.username}" if user.username else str(user.id)
        if len(name) > 28:
            name = name[:27] + "…"
        b.row(_btn(name, "ud", segment, int(user.id)))
    nav: list[InlineKeyboardButton] = []
    if page > 0:
        nav.append(_btn(ta(lang, "btn_prev"), "u", segment, page - 1))
    if page + 1 < pages:
        nav.append(_btn(ta(lang, "btn_next"), "u", segment, page + 1))
    if nav:
        b.row(*nav)
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()


def user_card_kb(lang: str, segment: str, user_id: int, username: str | None) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if username:
        b.row(
            InlineKeyboardButton(
                text=ta(lang, "btn_write"),
                url=f"https://t.me/{username}",
            )
        )
    else:
        b.row(
            InlineKeyboardButton(
                text=ta(lang, "btn_write"),
                url=f"tg://user?id={user_id}",
            )
        )
    b.row(_btn(ta(lang, "btn_back"), "u", segment, 0))
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()


def payments_kb(lang: str, period: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        _btn(ta(lang, "btn_today"), "p", "today"),
        _btn(ta(lang, "btn_week"), "p", "week"),
    )
    b.row(
        _btn(ta(lang, "btn_month"), "p", "month"),
        _btn(ta(lang, "btn_all"), "p", "all"),
    )
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()


def prices_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for code in PACKAGE_ORDER:
        b.row(_btn(ta(lang, f"pkg_{code}"), "pe", code))
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()


def broadcast_pick_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    pair: list[InlineKeyboardButton] = []
    for code in SEGMENTS:
        pair.append(_btn(ta(lang, f"seg_{code}"), "bs", code))
        if len(pair) == 2:
            b.row(*pair)
            pair = []
    if pair:
        b.row(*pair)
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()


def broadcast_confirm_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        _btn(ta(lang, "btn_bc_yes"), "by"),
        _btn(ta(lang, "btn_bc_no"), "bx"),
    )
    return b.as_markup()


def csv_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(_btn(ta(lang, "btn_csv_users"), "cu"))
    b.row(_btn(ta(lang, "btn_csv_tx"), "ct"))
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()


def back_home_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(_btn(ta(lang, "btn_home"), "h"))
    return b.as_markup()
