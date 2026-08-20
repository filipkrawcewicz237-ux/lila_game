from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


class LLMError(Exception):
    """Сбой провайдера (сеть, API, пустой ответ). Текст намерения в сообщение не кладём."""


class LLMTimeoutError(LLMError):
    pass


@dataclass(frozen=True)
class CellData:
    id: int
    level: int
    title: str
    short_meaning: str


@dataclass(frozen=True)
class RollRecord:
    cell: int
    title: str
    dice_value: int
    event: str  # none | arrow | trap | entry | stuck | stay


@dataclass(frozen=True)
class InterpretationResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: int


class LLMProvider(ABC):
    """Абстракция LLM. Смена Anthropic/OpenAI — только фабрика, не хэндлеры."""

    @abstractmethod
    async def complete(
        self,
        system: str,
        user_prompt: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> InterpretationResult:
        raise NotImplementedError

    @abstractmethod
    async def generate_interpretation(
        self,
        intention: str,
        current_cell: CellData,
        dice_value: int,
        roll_history: list[RollRecord],
        is_first_roll: bool,
        reached_goal: bool,
        *,
        language: str = "ru",
    ) -> InterpretationResult:
        raise NotImplementedError
