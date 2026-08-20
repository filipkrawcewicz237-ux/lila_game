from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db.models import User
from app.handlers.intention import ask_intention
from app.repositories.roll_repo import RollRepository
from app.ui.callbacks import SetCB
from app.ui.keyboards import home_only_kb, reset_confirm_kb, settings_kb
from app.ui.screens import edit_screen, settings_text
from app.ui.texts import t

router = Router(name="settings")


class SettingsStates(StatesGroup):
    waiting_hour = State()


@router.callback_query(SetCB.filter())
async def on_settings(
    callback: CallbackQuery,
    callback_data: SetCB,
    user: User,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    action = callback_data.a
    if action == "rem_on":
        user.reminders_enabled = True
        await state.clear()
        await edit_screen(callback, settings_text(user), settings_kb(user.language, True))
        return
    if action == "rem_off":
        user.reminders_enabled = False
        await state.clear()
        await edit_screen(callback, settings_text(user), settings_kb(user.language, False))
        return
    if action == "lang_ru":
        user.language = "ru"
        await state.clear()
        await edit_screen(callback, settings_text(user), settings_kb("ru", user.reminders_enabled))
        return
    if action == "lang_en":
        user.language = "en"
        await state.clear()
        await edit_screen(callback, settings_text(user), settings_kb("en", user.reminders_enabled))
        return
    if action == "time":
        await state.set_state(SettingsStates.waiting_hour)
        tz = get_settings().timezone
        await edit_screen(
            callback,
            t(user.language, "settings_ask_time", tz=tz),
            home_only_kb(user.language),
        )
        return
    if action == "intention":
        await ask_intention(callback, user, state)
        return
    if action == "reset":
        await edit_screen(
            callback,
            t(user.language, "reset_confirm"),
            reset_confirm_kb(user.language),
        )
        return
    if action == "reset_no":
        await state.clear()
        await edit_screen(
            callback,
            settings_text(user),
            settings_kb(user.language, user.reminders_enabled),
        )
        return
    if action == "reset_yes":
        user.entered_game = False
        user.current_cell = 0
        user.path_started_at = None
        await RollRepository(session).delete_for_user(user.id)
        logger.info("game reset user={}", user.id)
        await state.clear()
        await edit_screen(
            callback,
            t(user.language, "reset_done"),
            settings_kb(user.language, user.reminders_enabled),
        )
        return
    await callback.answer()


@router.message(SettingsStates.waiting_hour, F.text)
async def on_reminder_hour(message: Message, user: User, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if raw.isdigit() and 0 <= int(raw) <= 23:
        user.reminder_hour = int(raw)
        await state.clear()
        tz = get_settings().timezone
        await message.answer(
            t(user.language, "settings_time_ok", hour=user.reminder_hour, tz=tz),
            reply_markup=settings_kb(user.language, user.reminders_enabled),
        )
        return
    await message.answer(t(user.language, "settings_time_bad"))
