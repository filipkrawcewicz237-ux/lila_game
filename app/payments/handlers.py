from datetime import datetime, timezone

from aiogram import F, Router
from aiogram.types import Message, PreCheckoutQuery
from loguru import logger
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.payments.grant import grant_package
from app.payments.packages import get_package, parse_payload
from app.repositories.transaction_repo import TransactionRepository
from app.ui.keyboards import main_menu_kb
from app.ui.texts import t

router = Router(name="payments")


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    parsed = parse_payload(query.invoice_payload)
    if parsed is None or get_package(parsed[0]) is None:
        await query.answer(ok=False, error_message="Не удалось распознать пакет.")
        return
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_successful_payment(
    message: Message,
    session: AsyncSession,
    user: User,
) -> None:
    payment = message.successful_payment
    if payment is None:
        return
    parsed = parse_payload(payment.invoice_payload)
    if parsed is None:
        logger.error("successful_payment with bad payload: {}", payment.invoice_payload)
        return
    package_code, payload_user_id = parsed
    if payload_user_id != user.id:
        logger.warning(
            "payment user mismatch: payload={} actual={}",
            payload_user_id,
            user.id,
        )
        return
    package = get_package(package_code)
    if package is None:
        logger.error("unknown package in payment: {}", package_code)
        return

    lang = user.language
    tx_repo = TransactionRepository(session)
    try:
        created = await tx_repo.create_paid(
            user_id=user.id,
            package_code=package.code,
            amount_stars=payment.total_amount,
            charge_id=payment.telegram_payment_charge_id,
        )
    except IntegrityError:
        logger.info("duplicate payment ignored: {}", payment.telegram_payment_charge_id)
        await session.rollback()
        await message.answer(
            t(lang, "pay_already_processed"),
            reply_markup=main_menu_kb(lang),
        )
        return
    if created is None:
        logger.info("duplicate payment ignored: {}", payment.telegram_payment_charge_id)
        await message.answer(
            t(lang, "pay_already_processed"),
            reply_markup=main_menu_kb(lang),
        )
        return

    grant_package(user, package)
    logger.info(
        "payment ok user={} package={} stars={} charge={}",
        user.id,
        package.code,
        payment.total_amount,
        payment.telegram_payment_charge_id,
    )
    extra = ""
    if package.unlimited_days and user.unlimited_until:
        extra = t(
            user.language,
            "pay_unlimited_until",
            date=_fmt_dt(user.unlimited_until),
        )
    await message.answer(
        t(user.language, "pay_success", extra=extra),
        reply_markup=main_menu_kb(user.language),
    )


def _fmt_dt(value: datetime) -> str:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.strftime("%d.%m.%Y %H:%M UTC")
