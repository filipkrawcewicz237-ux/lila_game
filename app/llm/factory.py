from __future__ import annotations

from loguru import logger

from app.config import Settings
from app.llm.base import (
    CellData,
    InterpretationResult,
    LLMError,
    LLMProvider,
    RollRecord,
)


class DisabledProvider(LLMProvider):
    async def complete(
        self,
        system: str,
        user_prompt: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> InterpretationResult:
        raise LLMError("llm disabled")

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
        raise LLMError("llm disabled")


def create_llm_provider(settings: Settings) -> LLMProvider:
    name = (settings.llm_provider or "openai").strip().lower()
    timeout = settings.llm_timeout_seconds
    max_tokens = settings.llm_max_tokens
    model = settings.llm_model

    if name == "openai":
        if not settings.openai_api_key:
            logger.warning("OPENAI_API_KEY is empty — interpretations will use fallback text")
            return DisabledProvider()
        from app.llm.openai_provider import OpenAIProvider

        return OpenAIProvider(
            settings.openai_api_key,
            model,
            max_tokens=max_tokens,
            temperature=settings.llm_temperature,
            timeout_seconds=timeout,
        )

    if name == "anthropic":
        if not settings.anthropic_api_key:
            logger.warning("ANTHROPIC_API_KEY is empty — interpretations will use fallback text")
            return DisabledProvider()
        from app.llm.anthropic_provider import AnthropicProvider

        return AnthropicProvider(
            settings.anthropic_api_key,
            model,
            max_tokens=max_tokens,
            temperature=settings.llm_temperature,
            timeout_seconds=timeout,
        )

    logger.warning("unknown LLM_PROVIDER={} — interpretations will use fallback text", name)
    return DisabledProvider()
