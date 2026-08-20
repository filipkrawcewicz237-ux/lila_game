from aiogram.filters.callback_data import CallbackData


class MenuCB(CallbackData, prefix="m"):
    a: str


class PlayCB(CallbackData, prefix="p"):
    a: str


class ShopCB(CallbackData, prefix="s"):
    pkg: str


class SetCB(CallbackData, prefix="st"):
    a: str


class AdminCB(CallbackData, prefix="ad"):
    a: str
    v: str = "-"
    n: int = 0
