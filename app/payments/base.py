from abc import ABC, abstractmethod
from dataclasses import dataclass

from aiogram import Bot


@dataclass(frozen=True)
class Package:
    code: str
    stars: int
    rolls: int | None = None
    unlimited_days: int | None = None

    @property
    def is_unlimited(self) -> bool:
        return self.unlimited_days is not None


class PaymentProvider(ABC):
    """Абстракция провайдера. Сейчас — Stars, позже ЮKassa/CryptoBot без смены логики начисления."""

    @abstractmethod
    async def send_invoice(
        self,
        bot: Bot,
        chat_id: int,
        user_id: int,
        package: Package,
        *,
        lang: str = "ru",
    ) -> None:
        raise NotImplementedError
