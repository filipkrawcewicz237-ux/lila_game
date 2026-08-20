from datetime import datetime, timezone
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardMarkup, InputMediaPhoto, Message

from app.config import get_settings
from app.db.models import User
from app.domain.access import is_admin
from app.domain.board import GOAL_CELL, STUCK_CELLS, Board
from app.domain.game import MoveResult, needed_dice_for_stuck
from app.domain.rolls import can_roll, has_unlimited, is_awaiting_entry, next_free_refill_at
from app.llm.parse import split_interpretation
from app.ui.cell_media import caption_fits, cell_image_path
from app.ui.keyboards import (
    home_only_kb,
    main_menu_kb,
    play_kb,
    settings_kb,
    shop_kb,
)
from app.ui.texts import t

BOARD_IMAGE = Path(__file__).resolve().parents[2] / "assets" / "board.png"


def _tz() -> ZoneInfo:
    return ZoneInfo(get_settings().timezone)


def fmt_dt(value: datetime | None, lang: str, empty: str = "—") -> str:
    if value is None:
        return empty
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(_tz()).strftime("%d.%m.%Y %H:%M")


def fmt_date(value: datetime | None, empty: str = "—") -> str:
    if value is None:
        return empty
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(_tz()).strftime("%d.%m.%Y")


def rolls_line(user: User, lang: str) -> str:
    if is_admin(user.id):
        return t(lang, "rolls_line_admin")
    base = t(
        lang,
        "rolls_line_free_paid",
        free=user.free_rolls_left,
        paid=user.paid_rolls_balance,
    )
    if has_unlimited(user):
        date = fmt_dt(user.unlimited_until, lang)
        if user.free_rolls_left == 0 and user.paid_rolls_balance == 0:
            return t(lang, "rolls_line_unlimited", date=date)
        return t(lang, "rolls_line_unlimited_and", base=base, date=date)
    return base


def _has_photo(message: object) -> bool:
    return isinstance(message, Message) and bool(message.photo)


async def _replace_with_text(message: Message, text: str, markup: InlineKeyboardMarkup) -> None:
    try:
        await message.delete()
    except TelegramBadRequest:
        pass
    await message.answer(text, reply_markup=markup)


async def _ack(target: CallbackQuery) -> None:
    try:
        await target.answer()
    except TelegramBadRequest:
        pass


async def _delete_message(message: Message) -> None:
    try:
        await message.delete()
    except TelegramBadRequest:
        pass


async def show_screen(
    target: CallbackQuery | Message,
    text: str,
    markup: InlineKeyboardMarkup,
    *,
    cell_id: int | None = None,
    short_caption: str | None = None,
) -> None:
    """Текст экрана + картинка клетки из img/{id}.jpg, если файл есть."""
    image = cell_image_path(cell_id)
    if image is None:
        await edit_screen(target, text, markup)
        return

    photo = FSInputFile(image)
    split = not caption_fits(text)
    caption = (short_caption or text[:200]) if split else text

    if isinstance(target, Message):
        sent = await target.answer_photo(
            photo,
            caption=caption,
            reply_markup=None if split else markup,
        )
        if split:
            await sent.answer(text, reply_markup=markup)
        return

    message = target.message
    if not isinstance(message, Message):
        await _ack(target)
        return

    if _has_photo(message) and not split:
        try:
            await message.edit_media(
                media=InputMediaPhoto(media=photo, caption=caption, parse_mode="HTML"),
                reply_markup=markup,
            )
            await _ack(target)
            return
        except TelegramBadRequest:
            pass

    await _delete_message(message)
    sent = await message.answer_photo(
        photo,
        caption=caption,
        reply_markup=None if split else markup,
    )
    if split:
        await sent.answer(text, reply_markup=markup)
    await _ack(target)


async def edit_screen(
    target: CallbackQuery | Message,
    text: str,
    markup: InlineKeyboardMarkup,
) -> None:
    if isinstance(target, CallbackQuery):
        message = target.message
        if not isinstance(message, Message):
            await _ack(target)
            return
        if _has_photo(message):
            await _replace_with_text(message, text, markup)
            await _ack(target)
            return
        try:
            await message.edit_text(text, reply_markup=markup)
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).lower():
                await message.answer(text, reply_markup=markup)
        await _ack(target)
        return
    await target.answer(text, reply_markup=markup)


async def show_main_menu(target: CallbackQuery | Message, lang: str) -> None:
    text = main_menu_text(lang)
    markup = main_menu_kb(lang)
    photo = FSInputFile(BOARD_IMAGE)

    if isinstance(target, Message):
        await target.answer_photo(photo, caption=text, reply_markup=markup)
        return

    message = target.message
    if not isinstance(message, Message):
        await target.answer()
        return

    if _has_photo(message):
        try:
            await message.edit_caption(caption=text, reply_markup=markup)
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).lower():
                await message.answer_photo(photo, caption=text, reply_markup=markup)
        await target.answer()
        return

    try:
        await message.delete()
    except TelegramBadRequest:
        pass
    await message.answer_photo(photo, caption=text, reply_markup=markup)
    await target.answer()


def main_menu_text(lang: str) -> str:
    return f"{t(lang, 'main_title')}\n\n{t(lang, 'main_body')}"


def about_text(lang: str) -> str:
    return f"{t(lang, 'about_title')}\n\n{t(lang, 'about_body')}"


def play_idle_text(user: User, board: Board) -> str:
    lang = user.language
    if not user.entered_game:
        body = t(lang, "play_not_entered")
    else:
        if user.current_cell == 0:
            body = t(lang, "play_not_entered")
        else:
            cell = board.get(user.current_cell)
            body = t(
                lang,
                "play_in_game",
                cell=cell.id,
                title=cell.title,
                level=cell.level,
                meaning=cell.short_meaning,
            )
            if user.current_cell == GOAL_CELL:
                body += t(lang, "play_won_short")
            elif user.current_cell in STUCK_CELLS:
                body += t(
                    lang,
                    "play_stuck_hint",
                    needed=needed_dice_for_stuck(user.current_cell),
                )
    if is_awaiting_entry(user):
        body += t(lang, "play_entry_free")
        body += t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang))
    elif can_roll(user):
        body += t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang))
    else:
        paywall = f"{t(lang, 'paywall_title')}\n\n{t(lang, 'paywall_body')}"
        if user.entered_game and user.current_cell:
            body = f"{body}\n\n{paywall}"
        else:
            body = paywall
    return body


def play_markup(user: User) -> InlineKeyboardMarkup:
    finished = user.entered_game and user.current_cell == GOAL_CELL
    return play_kb(
        user.language,
        entered=user.entered_game,
        can_throw=bool(user.intention_set) and can_roll(user) and not finished,
        finished=finished,
    )


def format_roll_header(user: User, result: MoveResult, cell_title: str) -> str:
    lang = user.language
    lines = [t(lang, "roll_dice_line", dice=result.dice)]
    if result.cell_before <= 0:
        lines.append(t(lang, "roll_prev_outside"))
    else:
        lines.append(t(lang, "roll_prev_cell", cell=result.cell_before))

    if result.still_outside:
        return "\n".join(lines)

    if result.arrow_from is not None:
        if result.cell_after > result.arrow_from:
            lines.append(t(lang, "roll_arrow_lift", src=result.arrow_from))
        else:
            lines.append(t(lang, "roll_snake", src=result.arrow_from))

    if result.stayed and not result.entered_now:
        lines.append(t(lang, "roll_still_on", cell=result.cell_after))
    else:
        lines.append(t(lang, "roll_moved_to", cell=result.cell_after))

    title = escape(cell_title).strip()
    if title and not result.still_outside:
        lines.append(title)
    return "\n".join(lines)


def _bold_question(question: str) -> str:
    clean = escape(question.strip())
    if not clean:
        return ""
    return f"<b>{clean}</b>"


def format_llm_move(user: User, result: MoveResult, cell_title: str, llm_text: str) -> str:
    header = format_roll_header(user, result, cell_title)
    body, question = split_interpretation(llm_text)
    parts = [header]
    if body:
        parts.append(escape(body))
    if question:
        parts.append(_bold_question(question))
    parts.append(t(user.language, "play_rolls_left", rolls_line=rolls_line(user, user.language)).strip())
    return "\n\n".join(part for part in parts if part)


def format_move(user: User, board: Board, result: MoveResult) -> str:
    lang = user.language
    parts: list[str] = []

    if result.already_complete:
        parts.append(t(lang, "roll_already_won"))
        return "\n\n".join(parts)

    if result.still_outside:
        parts.append(format_roll_header(user, result, ""))
        parts.append(t(lang, "roll_miss_entry"))
        parts.append(t(lang, "play_entry_free").strip())
        return "\n\n".join(parts)

    cell = board.get(result.cell_after) if result.cell_after else None
    if cell is not None:
        parts.append(format_roll_header(user, result, cell.title))
    else:
        parts.append(format_roll_header(user, result, ""))

    if result.entered_now and cell is not None:
        parts.append(t(lang, "roll_entered", meaning=cell.short_meaning))
        if cell.reflection_question:
            parts.append(_bold_question(cell.reflection_question))
        parts.append(t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang)).strip())
        return "\n\n".join(parts)

    if result.stayed and result.stuck:
        parts.append(
            t(
                lang,
                "roll_stayed_stuck",
                cell=result.cell_after,
                needed=needed_dice_for_stuck(result.cell_after),
            )
        )
        parts.append(t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang)).strip())
        return "\n\n".join(parts)

    if result.stayed and not result.won:
        parts.append(t(lang, "roll_stayed_board"))
        parts.append(t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang)).strip())
        return "\n\n".join(parts)

    if cell is None:
        parts.append(t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang)).strip())
        return "\n\n".join(parts)

    if result.won:
        parts.append(t(lang, "roll_won", meaning=cell.short_meaning))
    else:
        parts.append(t(lang, "roll_moved", level=cell.level, meaning=cell.short_meaning))

    if result.cell_after in STUCK_CELLS:
        parts.append(
            t(
                lang,
                "play_stuck_hint",
                needed=needed_dice_for_stuck(result.cell_after),
            ).strip()
        )

    if cell.reflection_question:
        parts.append(_bold_question(cell.reflection_question))
    parts.append(t(lang, "play_rolls_left", rolls_line=rolls_line(user, lang)).strip())
    return "\n\n".join(part for part in parts if part)


def shop_text(lang: str) -> str:
    return f"{t(lang, 'shop_title')}\n\n{t(lang, 'shop_body')}"


def profile_text(user: User) -> str:
    lang = user.language
    settings = get_settings()
    if is_admin(user.id):
        unlimited = t(lang, "unlimited_admin")
    elif has_unlimited(user):
        unlimited = t(lang, "unlimited_until", date=fmt_dt(user.unlimited_until, lang))
    else:
        unlimited = t(lang, "unlimited_no")
    refill_at = next_free_refill_at(user, settings.free_rolls_refill_days)
    return (
        f"{t(lang, 'profile_title')}\n\n"
        + t(
            lang,
            "profile_body",
            free=user.free_rolls_left,
            paid=user.paid_rolls_balance,
            unlimited=unlimited,
            reminders=t(lang, "yes" if user.reminders_enabled else "no"),
            language=t(lang, f"lang_name_{user.language}"),
            refill=fmt_dt(refill_at, lang),
        )
    )


def settings_text(user: User) -> str:
    lang = user.language
    tz_name = get_settings().timezone
    return (
        f"{t(lang, 'settings_title')}\n\n"
        + t(
            lang,
            "settings_body",
            reminders=t(lang, "yes" if user.reminders_enabled else "no"),
            hour=user.reminder_hour,
            tz=tz_name,
            language=t(lang, f"lang_name_{user.language}"),
        )
    )


def path_text(user: User, board: Board, history_lines: list[str]) -> str:
    lang = user.language
    head = t(lang, "path_title")
    if not user.entered_game:
        body = t(lang, "path_not_started")
    else:
        cell = board.get(user.current_cell) if user.current_cell else None
        title = cell.title if cell else t(lang, "cell_outside")
        level = cell.level if cell else "—"
        cell_id = cell.id if cell else "—"
        body = t(
            lang,
            "path_body",
            cell=cell_id,
            title=title,
            level=level,
            started=fmt_date(user.path_started_at),
            completed=user.paths_completed,
        )
    if history_lines:
        body += t(lang, "path_history", lines="\n".join(history_lines))
    else:
        body += t(lang, "path_history_empty")
    return f"{head}\n\n{body}"


def cosmic_analysis_text(lang: str, body: str) -> str:
    safe = escape(body.strip())
    text = f"{t(lang, 'path_analysis_title')}\n\n{safe}"
    if len(text) > 4000:
        return text[:3990] + "…"
    return text


def history_line(user: User, when: datetime, dice: int, before: int, after: int) -> str:
    lang = user.language
    before_s = t(lang, "cell_outside") if before == 0 else str(before)
    after_s = t(lang, "cell_outside") if after == 0 else str(after)
    return t(
        lang,
        "path_history_line",
        when=fmt_dt(when, lang),
        dice=dice,
        before=before_s,
        after=after_s,
    )


__all__ = [
    "edit_screen",
    "show_main_menu",
    "main_menu_text",
    "about_text",
    "play_idle_text",
    "play_markup",
    "format_move",
    "format_llm_move",
    "format_roll_header",
    "show_screen",
    "shop_text",
    "profile_text",
    "settings_text",
    "path_text",
    "cosmic_analysis_text",
    "history_line",
    "home_only_kb",
    "main_menu_kb",
    "shop_kb",
    "settings_kb",
]
