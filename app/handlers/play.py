import asyncio
from datetime import datetime, timezone
from random import randint
from time import perf_counter

from aiogram import Bot, Router
from aiogram.enums import ChatAction
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db.models import User
from app.domain.board import GOAL_CELL, Board
from app.domain.game import resolve_move
from app.domain.rolls import can_roll, consume_roll
from app.handlers.intention import ask_intention
from app.llm.base import LLMProvider
from app.llm.history import cell_to_data, history_to_records, should_interpret
from app.llm.service import interpret_roll
from app.payments.base import PaymentProvider
from app.payments.packages import get_package
from app.repositories.roll_repo import RollRepository
from app.repositories.user_repo import UserRepository
from app.ui.callbacks import PlayCB, ShopCB
from app.ui.screens import (
    format_llm_move,
    format_move,
    format_roll_header,
    play_idle_text,
    play_markup,
    show_screen,
)
from app.ui.texts import t

router = Router(name="play")

DICE_ANIMATION_SEC = 3.8


async def _throw_dice(bot: Bot, chat_id: int) -> tuple[int, Message | None]:
    try:
        message = await bot.send_dice(chat_id=chat_id, emoji="🎲")
        if message.dice and message.dice.value:
            return message.dice.value, message
    except TelegramBadRequest:
        logger.warning("send_dice failed, fallback to local roll")
    return randint(1, 6), None


@router.callback_query(PlayCB.filter())
async def on_play(
    callback: CallbackQuery,
    callback_data: PlayCB,
    user: User,
    session: AsyncSession,
    board: Board,
    bot: Bot,
    llm: LLMProvider,
    state: FSMContext,
) -> None:
    if callback_data.a == "new":
        user.entered_game = False
        user.current_cell = 0
        user.path_started_at = None
        await show_screen(callback, play_idle_text(user, board), play_markup(user))
        return

    if callback_data.a != "roll":
        await callback.answer()
        return

    if not user.intention_set:
        await ask_intention(callback, user, state)
        return

    if user.entered_game and user.current_cell == GOAL_CELL:
        await show_screen(
            callback,
            play_idle_text(user, board),
            play_markup(user),
            cell_id=GOAL_CELL,
        )
        return

    if not can_roll(user):
        await show_screen(
            callback,
            play_idle_text(user, board),
            play_markup(user),
            cell_id=user.current_cell if user.entered_game else None,
        )
        return

    chat_id = callback.message.chat.id if callback.message else user.id
    await callback.answer()
    started = perf_counter()
    dice, dice_msg = await _throw_dice(bot, chat_id)
    if dice_msg is not None and isinstance(callback.message, Message):
        try:
            await callback.message.delete()
        except TelegramBadRequest:
            pass

    consume_roll(user)
    UserRepository.touch_roll(user)

    result = resolve_move(user.entered_game, user.current_cell, dice, board)
    if result.entered_now:
        user.entered_game = True
        user.current_cell = result.cell_after
        user.path_started_at = datetime.now(timezone.utc)
    elif not result.still_outside and not result.already_complete:
        user.current_cell = result.cell_after
        if result.won:
            user.paths_completed += 1

    roll_repo = RollRepository(session)
    previous = list(reversed(await roll_repo.latest(user.id, limit=8)))
    await roll_repo.add(
        user_id=user.id,
        cell_before=result.cell_before,
        dice_value=dice,
        cell_after=result.cell_after,
    )
    logger.info(
        "roll user={} dice={} {} -> {} entered={}",
        user.id,
        dice,
        result.cell_before,
        result.cell_after,
        user.entered_game,
    )

    llm_text: str | None = None
    if should_interpret(result):
        cell = board.get(result.cell_after)
        history = history_to_records(
            board,
            [(row.cell_before, row.dice_value, row.cell_after) for row in previous],
        )
        await bot.send_chat_action(chat_id, ChatAction.TYPING)
        llm_text = await interpret_roll(
            provider=llm,
            settings=get_settings(),
            session=session,
            user_id=user.id,
            intention=user.intention_text or "",
            current_cell=cell_to_data(cell),
            dice_value=dice,
            roll_history=history,
            is_first_roll=result.entered_now,
            reached_goal=result.won,
            language=user.language,
        )

    remaining = DICE_ANIMATION_SEC - (perf_counter() - started)
    if remaining > 0:
        await asyncio.sleep(remaining)

    if llm_text:
        cell = board.get(result.cell_after)
        text = format_llm_move(user, result, cell.title, llm_text)
        short = format_roll_header(user, result, cell.title)
        cell_id = cell.id
    else:
        text = format_move(user, board, result)
        cell_id = result.cell_after or None
        short = None
        if cell_id:
            cell = board.get(cell_id)
            short = format_roll_header(user, result, cell.title)

    target: CallbackQuery | Message = dice_msg if dice_msg is not None else callback
    await show_screen(
        target,
        text,
        play_markup(user),
        cell_id=cell_id,
        short_caption=short,
    )


@router.callback_query(ShopCB.filter())
async def on_shop_buy(
    callback: CallbackQuery,
    callback_data: ShopCB,
    user: User,
    bot: Bot,
    payments: PaymentProvider,
) -> None:
    package = get_package(callback_data.pkg)
    if package is None:
        await callback.answer(t(user.language, "error_generic"), show_alert=True)
        return
    await callback.answer()
    chat = callback.message.chat if callback.message else None
    if chat is None:
        return
    await payments.send_invoice(
        bot,
        chat.id,
        user.id,
        package,
        lang=user.language,
    )
