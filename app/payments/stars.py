from aiogram import Bot
from aiogram.types import LabeledPrice

from app.payments.base import Package, PaymentProvider
from app.payments.packages import make_payload
from app.ui.texts import t


class StarsPaymentProvider(PaymentProvider):
    async def send_invoice(
        self,
        bot: Bot,
        chat_id: int,
        user_id: int,
        package: Package,
        *,
        lang: str = "ru",
    ) -> None:
        await bot.send_invoice(
            chat_id=chat_id,
            title=t(lang, f"pkg_{package.code}_title"),
            description=t(lang, f"pkg_{package.code}_desc"),
            payload=make_payload(package.code, user_id),
            currency="XTR",
            prices=[
                LabeledPrice(
                    label=t(lang, f"pkg_{package.code}_title"),
                    amount=package.stars,
                )
            ],
        )
