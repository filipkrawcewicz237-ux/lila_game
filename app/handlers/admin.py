from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin.analytics import AdminAnalytics
from app.admin.broadcast import run_broadcast
from app.admin.export import payments_csv, users_csv
from app.admin.keyboards import (
    back_home_kb,
    broadcast_confirm_kb,
    broadcast_pick_kb,
    csv_kb,
    home_kb,
    payments_kb,
    prices_kb,
    user_card_kb,
    users_kb,
)
from app.admin.texts import PERIODS, SEGMENTS, ta
from app.admin.views import (
    home_text,
    payments_text,
    pkg_title,
    prices_text,
    user_card_text,
    users_screen,
)
from app.db.models import User
from app.domain.access import is_admin
from app.payments.packages import PACKAGES, get_package
from app.payments.price_store import update_package_stars
from app.ui.callbacks import AdminCB
from app.ui.screens import edit_screen

router = Router(name="admin")

PRICE_MIN = 1
PRICE_MAX = 100_000
PREVIEW_LIMIT = 700


class AdminStates(StatesGroup):
    waiting_price = State()
    waiting_broadcast = State()
    confirm_broadcast = State()


def _lang(user: User) -> str:
    return user.language or "ru"


async def _show_home(target: CallbackQuery | Message, session: AsyncSession, lang: str) -> None:
    analytics = AdminAnalytics(session)
    text = await home_text(analytics, lang)
    if isinstance(target, Message):
        await target.answer(text, reply_markup=home_kb(lang))
        return
    await edit_screen(target, text, home_kb(lang))


async def _show_users(
    callback: CallbackQuery,
    session: AsyncSession,
    lang: str,
    segment: str,
    page: int,
) -> None:
    if segment not in SEGMENTS:
        segment = "all"
    analytics = AdminAnalytics(session)
    text, users, page, pages = await users_screen(analytics, lang, segment, page)
    await edit_screen(callback, text, users_kb(lang, segment, page, pages, users))


@router.message(Command("admin"))
async def cmd_admin(
    message: Message,
    user: User,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    if not is_admin(user.id):
        return
    await state.clear()
    await _show_home(message, session, _lang(user))


@router.callback_query(AdminCB.filter())
async def on_admin(
    callback: CallbackQuery,
    callback_data: AdminCB,
    user: User,
    session: AsyncSession,
    state: FSMContext,
    bot: Bot,
) -> None:
    if not is_admin(user.id):
        await callback.answer()
        return
    lang = _lang(user)
    action = callback_data.a
    value = callback_data.v
    number = callback_data.n

    if action == "x":
        await state.clear()
        if callback.message:
            try:
                await callback.message.delete()
            except Exception:
                pass
        await callback.answer(ta(lang, "closed"))
        return

    if action == "h":
        await state.clear()
        await _show_home(callback, session, lang)
        return

    if action == "u":
        await state.clear()
        await _show_users(callback, session, lang, value, number)
        return

    if action == "ud":
        await state.clear()
        target = await session.get(User, number)
        if target is None:
            await _show_home(callback, session, lang)
            return
        segment = value if value in SEGMENTS else "all"
        analytics = AdminAnalytics(session)
        text = await user_card_text(analytics, lang, target)
        await edit_screen(
            callback,
            text,
            user_card_kb(lang, segment, target.id, target.username),
        )
        return

    if action == "p":
        await state.clear()
        period = value if value in PERIODS else "week"
        analytics = AdminAnalytics(session)
        text = await payments_text(analytics, lang, period)
        await edit_screen(callback, text, payments_kb(lang, period))
        return

    if action == "pr":
        await state.clear()
        await edit_screen(callback, prices_text(lang), prices_kb(lang))
        return

    if action == "pe":
        if value not in PACKAGES:
            await callback.answer()
            return
        pkg = get_package(value)
        stars = pkg.stars if pkg else PACKAGES[value].stars
        await state.set_state(AdminStates.waiting_price)
        await state.update_data(package_code=value)
        await edit_screen(
            callback,
            ta(lang, "price_ask", title=pkg_title(lang, value), stars=stars),
            back_home_kb(lang),
        )
        return

    if action == "bc":
        await state.clear()
        await edit_screen(
            callback,
            f"{ta(lang, 'bc_title')}\n\n{ta(lang, 'bc_pick')}",
            broadcast_pick_kb(lang),
        )
        return

    if action == "bs":
        segment = value if value in SEGMENTS else "all"
        analytics = AdminAnalytics(session)
        recipients = await analytics.user_ids_for_broadcast(segment)
        if not recipients:
            await edit_screen(
                callback,
                ta(lang, "bc_none", segment=ta(lang, f"seg_{segment}")),
                broadcast_pick_kb(lang),
            )
            return
        await state.set_state(AdminStates.waiting_broadcast)
        await state.update_data(segment=segment, recipients=recipients)
        await edit_screen(
            callback,
            ta(
                lang,
                "bc_ask",
                segment=ta(lang, f"seg_{segment}"),
                count=len(recipients),
            ),
            back_home_kb(lang),
        )
        return

    if action == "by":
        data = await state.get_data()
        text = (data.get("text") or "").strip()
        photo_id = data.get("photo_id")
        recipients = data.get("recipients") or []
        await state.clear()
        if (not text and not photo_id) or not recipients:
            await _show_home(callback, session, lang)
            return
        await callback.answer(ta(lang, "bc_started"))
        ok, blocked, errors = await run_broadcast(
            bot,
            session,
            recipients,
            text,
            photo_id=photo_id,
        )
        await edit_screen(
            callback,
            ta(lang, "bc_done", ok=ok, blocked=blocked, errors=errors),
            home_kb(lang),
        )
        return

    if action == "bx":
        await state.clear()
        await edit_screen(callback, ta(lang, "bc_cancel"), home_kb(lang))
        return

    if action == "csv":
        await state.clear()
        await edit_screen(
            callback,
            f"{ta(lang, 'btn_csv')}",
            csv_kb(lang),
        )
        return

    if action == "cu":
        analytics = AdminAnalytics(session)
        payload = users_csv(await analytics.export_users_rows())
        if callback.message:
            await callback.message.answer_document(
                BufferedInputFile(payload, filename=ta(lang, "csv_users_name"))
            )
        await callback.answer()
        return

    if action == "ct":
        analytics = AdminAnalytics(session)
        payload = payments_csv(await analytics.export_payments_rows())
        if callback.message:
            await callback.message.answer_document(
                BufferedInputFile(payload, filename=ta(lang, "csv_tx_name"))
            )
        await callback.answer()
        return

    await _show_home(callback, session, lang)


@router.message(AdminStates.waiting_price, F.text)
async def on_price_value(
    message: Message,
    user: User,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    if not is_admin(user.id):
        return
    lang = _lang(user)
    raw = (message.text or "").strip()
    if not raw.isdigit() or not (PRICE_MIN <= int(raw) <= PRICE_MAX):
        await message.answer(ta(lang, "price_bad"))
        return
    data = await state.get_data()
    code = data.get("package_code")
    await state.clear()
    if code not in PACKAGES:
        await _show_home(message, session, lang)
        return
    stars = int(raw)
    await update_package_stars(session, code, stars)
    await message.answer(
        ta(lang, "price_ok", title=pkg_title(lang, code), stars=stars),
        reply_markup=prices_kb(lang),
    )


@router.message(AdminStates.waiting_broadcast, F.photo)
async def on_broadcast_photo(message: Message, user: User, state: FSMContext) -> None:
    if not is_admin(user.id) or not message.photo:
        return
    await _confirm_broadcast_draft(
        message,
        user,
        state,
        text=(message.caption or "").strip(),
        photo_id=message.photo[-1].file_id,
    )


@router.message(AdminStates.waiting_broadcast, F.document)
async def on_broadcast_document(message: Message, user: User, state: FSMContext) -> None:
    if not is_admin(user.id) or message.document is None:
        return
    mime = (message.document.mime_type or "").lower()
    if not mime.startswith("image/"):
        return
    await _confirm_broadcast_draft(
        message,
        user,
        state,
        text=(message.caption or "").strip(),
        photo_id=message.document.file_id,
    )


@router.message(AdminStates.waiting_broadcast, F.text)
async def on_broadcast_text(message: Message, user: User, state: FSMContext) -> None:
    if not is_admin(user.id):
        return
    text = (message.text or "").strip()
    if not text:
        return
    await _confirm_broadcast_draft(message, user, state, text=text, photo_id=None)


async def _confirm_broadcast_draft(
    message: Message,
    user: User,
    state: FSMContext,
    *,
    text: str,
    photo_id: str | None,
) -> None:
    lang = _lang(user)
    data = await state.get_data()
    recipients = data.get("recipients") or []
    preview_src = text if text else ta(lang, "bc_photo_only")
    preview = preview_src if len(preview_src) <= PREVIEW_LIMIT else preview_src[:PREVIEW_LIMIT] + "…"
    body = f"{ta(lang, 'bc_confirm', count=len(recipients))}\n\n{escape(preview)}"
    await state.set_state(AdminStates.confirm_broadcast)
    await state.update_data(text=text, photo_id=photo_id)
    markup = broadcast_confirm_kb(lang)
    if photo_id:
        caption = body if len(body) <= 1024 else ta(lang, "bc_confirm", count=len(recipients))
        await message.answer_photo(photo_id, caption=caption, reply_markup=markup)
        return
    await message.answer(body, reply_markup=markup)
