from aiogram import Bot, Router
from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db.models import User
from app.domain.board import Board
from app.handlers.intention import ask_intention
from app.llm.base import LLMProvider
from app.llm.history import history_to_records
from app.llm.prompts import COSMIC_ANALYSIS_PROMPT, build_path_analysis_prompt
from app.llm.service import analyze_path
from app.repositories.roll_repo import RollRepository
from app.ui.callbacks import MenuCB
from app.ui.keyboards import home_only_kb, path_analysis_kb, path_kb, settings_kb, shop_kb
from app.ui.screens import (
    about_text,
    cosmic_analysis_text,
    edit_screen,
    history_line,
    path_text,
    play_idle_text,
    play_markup,
    profile_text,
    settings_text,
    shop_text,
    show_main_menu,
    show_screen,
)
from app.ui.texts import t

router = Router(name="menu")

MIN_PATH_ROLLS = 2


async def _show_path(callback: CallbackQuery, user: User, session: AsyncSession, board: Board) -> None:
    rolls = await RollRepository(session).latest(user.id, limit=5)
    lines = [
        history_line(user, row.created_at, row.dice_value, row.cell_before, row.cell_after)
        for row in rolls
    ]
    await edit_screen(callback, path_text(user, board, lines), path_kb(user.language))


@router.callback_query(MenuCB.filter())
async def on_menu(
    callback: CallbackQuery,
    callback_data: MenuCB,
    user: User,
    session: AsyncSession,
    board: Board,
    state: FSMContext,
    bot: Bot,
    llm: LLMProvider,
) -> None:
    await state.clear()
    lang = user.language
    action = callback_data.a

    if action == "home":
        await show_main_menu(callback, lang)
        return
    if action == "play":
        if not user.intention_set:
            await ask_intention(callback, user, state)
            return
        await show_screen(
            callback,
            play_idle_text(user, board),
            play_markup(user),
            cell_id=user.current_cell if user.entered_game else None,
        )
        return
    if action == "about":
        await edit_screen(callback, about_text(lang), home_only_kb(lang))
        return
    if action == "path":
        await _show_path(callback, user, session, board)
        return
    if action == "cosmos":
        await _show_cosmic_analysis(callback, user, session, board, bot, llm)
        return
    if action == "shop":
        await edit_screen(callback, shop_text(lang), shop_kb(lang))
        return
    if action == "settings":
        await edit_screen(callback, settings_text(user), settings_kb(lang, user.reminders_enabled))
        return
    if action == "profile":
        await edit_screen(callback, profile_text(user), home_only_kb(lang))
        return

    await show_main_menu(callback, lang)


async def _show_cosmic_analysis(
    callback: CallbackQuery,
    user: User,
    session: AsyncSession,
    board: Board,
    bot: Bot,
    llm: LLMProvider,
) -> None:
    lang = user.language
    rows = list(reversed(await RollRepository(session).latest(user.id, limit=24)))
    history = history_to_records(
        board,
        [(row.cell_before, row.dice_value, row.cell_after) for row in rows],
    )
    if len(history) < MIN_PATH_ROLLS:
        await edit_screen(
            callback,
            t(lang, "path_analysis_need_rolls"),
            path_kb(lang),
        )
        return

    if user.entered_game and user.current_cell:
        cell = board.get(user.current_cell)
        current_label = f"{cell.id} «{cell.title}»"
    else:
        current_label = "ещё за порогом" if lang == "ru" else "still at the threshold"

    user_prompt = build_path_analysis_prompt(
        intention=user.intention_text or "",
        current_cell=current_label,
        roll_history=history,
        paths_completed=user.paths_completed,
        language=lang,
    )
    chat_id = callback.message.chat.id if callback.message else user.id
    await callback.answer()
    await bot.send_chat_action(chat_id, ChatAction.TYPING)

    text = await analyze_path(
        provider=llm,
        settings=get_settings(),
        session=session,
        user_id=user.id,
        system=COSMIC_ANALYSIS_PROMPT,
        user_prompt=user_prompt,
    )
    if not text:
        await edit_screen(callback, t(lang, "path_analysis_fail"), path_kb(lang))
        return
    await edit_screen(
        callback,
        cosmic_analysis_text(lang, text),
        path_analysis_kb(lang),
    )
