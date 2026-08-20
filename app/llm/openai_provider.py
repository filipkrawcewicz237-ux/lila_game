from __future__ import annotations

import time

from loguru import logger
from openai import APIError, APITimeoutError, AsyncOpenAI

from app.llm.base import (
    CellData,
    InterpretationResult,
    LLMError,
    LLMProvider,
    LLMTimeoutError,
    RollRecord,
)
from app.llm.prompts import SYSTEM_PROMPT, build_user_prompt


class OpenAIProvider(LLMProvider):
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
        self._client = AsyncOpenAI(api_key=api_key, timeout=timeout_seconds)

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
            response = await self._client.chat.completions.create(
                model=self._model,
                max_tokens=max_tokens or self._max_tokens,
                temperature=self._temperature if temperature is None else temperature,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except APITimeoutError as exc:
            logger.warning("llm timeout provider=openai model={}", self._model)
            raise LLMTimeoutError("openai timeout") from exc
        except APIError as exc:
            logger.warning("llm api error provider=openai type={}", type(exc).__name__)
            raise LLMError("openai api error") from exc

        latency_ms = int((time.perf_counter() - started) * 1000)
        text = ""
        if response.choices:
            text = (response.choices[0].message.content or "").strip()
        if not text:
            raise LLMError("openai empty response")

        usage = response.usage
        input_tokens = int(getattr(usage, "prompt_tokens", 0) or 0)
        output_tokens = int(getattr(usage, "completion_tokens", 0) or 0)
        logger.info(
            "llm ok provider=openai model={} latency_ms={} in={} out={}",
            self._model,
            latency_ms,
            input_tokens,
            output_tokens,
        )
        return InterpretationResult(
            text=text,
            model=self._model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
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
        result = await self.complete(SYSTEM_PROMPT, user_prompt)
        logger.info("llm cell={}", current_cell.id)
        return result
