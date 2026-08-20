from __future__ import annotations

import time

import anthropic
from anthropic import AsyncAnthropic
from loguru import logger

from app.llm.base import (
    CellData,
    InterpretationResult,
    LLMError,
    LLMProvider,
    LLMTimeoutError,
    RollRecord,
)
from app.llm.prompts import SYSTEM_PROMPT, build_user_prompt


class AnthropicProvider(LLMProvider):
    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        max_tokens: int = 800,
        temperature: float = 0.95,
        timeout_seconds: float = 12.0,
    ) -> None:
        self._model = model
        self._max_tokens = max_tokens
        self._temperature = temperature
        self._client = AsyncAnthropic(api_key=api_key, timeout=timeout_seconds)

    async def complete(
        self,
        system: str,
        user_prompt: str,
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> InterpretationResult:
        started = time.perf_counter()
        try:
            response = await self._client.messages.create(
                model=self._model,
                max_tokens=max_tokens or self._max_tokens,
                temperature=self._temperature if temperature is None else temperature,
                system=system,
                messages=[{"role": "user", "content": user_prompt}],
            )
        except anthropic.APITimeoutError as exc:
            logger.warning("llm timeout provider=anthropic model={}", self._model)
            raise LLMTimeoutError("anthropic timeout") from exc
        except anthropic.APIError as exc:
            logger.warning("llm api error provider=anthropic type={}", type(exc).__name__)
            raise LLMError("anthropic api error") from exc

        latency_ms = int((time.perf_counter() - started) * 1000)
        text = _extract_text(response)
        if not text:
            raise LLMError("anthropic empty response")
        usage = getattr(response, "usage", None)
        return InterpretationResult(
            text=text,
            model=self._model,
            input_tokens=int(getattr(usage, "input_tokens", 0) or 0),
            output_tokens=int(getattr(usage, "output_tokens", 0) or 0),
            latency_ms=latency_ms,
        )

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
        user_prompt = build_user_prompt(
            intention=intention,
            current_cell=current_cell,
            dice_value=dice_value,
            roll_history=roll_history,
            is_first_roll=is_first_roll,
            reached_goal=reached_goal,
            language=language,
        )
        return await self.complete(SYSTEM_PROMPT, user_prompt)


def _extract_text(response: object) -> str:
    chunks: list[str] = []
    for block in getattr(response, "content", []) or []:
        if getattr(block, "type", None) == "text":
            value = getattr(block, "text", "") or ""
            if value.strip():
                chunks.append(value.strip())
    return "\n\n".join(chunks).strip()
