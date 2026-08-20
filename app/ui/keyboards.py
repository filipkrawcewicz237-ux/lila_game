from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.payments.packages import PACKAGE_ORDER, get_package
from app.ui.callbacks import MenuCB, PlayCB, SetCB, ShopCB
from app.ui.texts import t


def _btn(text: str, cb: MenuCB | PlayCB | SetCB | ShopCB) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=cb.pack())


def home_btn(lang: str) -> InlineKeyboardButton:
    return _btn(t(lang, "btn_home"), MenuCB(a="home"))


def main_menu_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(_btn(t(lang, "btn_play"), MenuCB(a="play")))
    b.row(_btn(t(lang, "btn_about"), MenuCB(a="about")))
    b.row(_btn(t(lang, "btn_path"), MenuCB(a="path")))
    b.row(_btn(t(lang, "btn_shop"), MenuCB(a="shop")))
    b.row(_btn(t(lang, "btn_settings"), MenuCB(a="settings")))
    b.row(_btn(t(lang, "btn_profile"), MenuCB(a="profile")))
    return b.as_markup()


def play_kb(
    lang: str,
    *,
    entered: bool,
    can_throw: bool,
    finished: bool,
) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if finished:
        b.row(_btn(t(lang, "btn_new_path"), PlayCB(a="new")))
    elif can_throw:
        key = "btn_roll" if entered else "btn_roll_need_six"
        b.row(_btn(t(lang, key), PlayCB(a="roll")))
    else:
        for code in PACKAGE_ORDER:
            pkg = get_package(code)
            stars = pkg.stars if pkg else 0
            b.row(_btn(t(lang, f"btn_pkg_{code}", stars=stars), ShopCB(pkg=code)))
    b.row(_btn(t(lang, "btn_back"), MenuCB(a="home")))
    return b.as_markup()


def shop_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for code in PACKAGE_ORDER:
        pkg = get_package(code)
        stars = pkg.stars if pkg else 0
        b.row(_btn(t(lang, f"btn_pkg_{code}", stars=stars), ShopCB(pkg=code)))
    b.row(_btn(t(lang, "btn_back"), MenuCB(a="home")))
    return b.as_markup()


def settings_kb(lang: str, reminders_on: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    rem_key = "btn_remind_on" if reminders_on else "btn_remind_off"
    rem_action = "rem_off" if reminders_on else "rem_on"
    b.row(_btn(t(lang, rem_key), SetCB(a=rem_action)))
    b.row(_btn(t(lang, "btn_set_time"), SetCB(a="time")))
    b.row(_btn(t(lang, "btn_edit_intention"), SetCB(a="intention")))
    b.row(_btn(t(lang, "btn_reset_game"), SetCB(a="reset")))
    b.row(
        _btn(t(lang, "btn_lang_ru"), SetCB(a="lang_ru")),
        _btn(t(lang, "btn_lang_en"), SetCB(a="lang_en")),
    )
    b.row(home_btn(lang))
    return b.as_markup()


def path_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(_btn(t(lang, "btn_cosmic"), MenuCB(a="cosmos")))
    b.row(home_btn(lang))
    return b.as_markup()


def path_analysis_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(_btn(t(lang, "btn_back"), MenuCB(a="path")))
    b.row(home_btn(lang))
    return b.as_markup()


def reset_confirm_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        _btn(t(lang, "btn_reset_yes"), SetCB(a="reset_yes")),
        _btn(t(lang, "btn_reset_no"), SetCB(a="reset_no")),
    )
    return b.as_markup()


def home_only_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(home_btn(lang))
    return b.as_markup()
