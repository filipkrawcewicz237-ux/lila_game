from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from app.db.models import User
from app.ui.keyboards import home_only_kb
from app.ui.screens import edit_screen, play_markup
from app.ui.texts import t

router = Router(name="intention")

INTENTION_MIN = 3
INTENTION_MAX = 800


class IntentionStates(StatesGroup):
    waiting = State()


async def ask_intention(callback: CallbackQuery, user: User, state: FSMContext) -> None:
    await state.set_state(IntentionStates.waiting)
    await edit_screen(
        callback,
        t(user.language, "intention_prompt"),
        home_only_kb(user.language),
    )


@router.message(IntentionStates.waiting, F.text)
async def on_intention_text(
    message: Message,
    user: User,
    state: FSMContext,
) -> None:
    raw = (message.text or "").strip()
    lang = user.language
    if len(raw) < INTENTION_MIN:
        await message.answer(t(lang, "intention_too_short"))
        return
    if len(raw) > INTENTION_MAX:
        await message.answer(t(lang, "intention_too_long"))
        return
    user.intention_text = raw
    user.intention_set = True
    await state.clear()
    await message.answer(
        t(lang, "intention_confirm"),
        reply_markup=play_markup(user),
    )
