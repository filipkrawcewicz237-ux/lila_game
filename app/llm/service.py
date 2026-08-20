from __future__ import annotations

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.llm.base import CellData, LLMError, LLMProvider, LLMTimeoutError, RollRecord
from app.llm.rate_limit import allow_llm_call, mark_llm_call
from app.repositories.llm_usage_repo import LlmUsageRepository


async def interpret_roll(
    *,
    provider: LLMProvider,
    settings: Settings,
    session: AsyncSession,
    user_id: int,
    intention: str,
    current_cell: CellData,
    dice_value: int,
    roll_history: list[RollRecord],
    is_first_roll: bool,
    reached_goal: bool,
    language: str,
) -> str | None:
    if not intention.strip():
        return None
    if not allow_llm_call(user_id, settings.llm_min_interval_seconds):
        logger.info("llm skip rate_limit user={} cell={}", user_id, current_cell.id)
        await LlmUsageRepository(session).add(
            user_id=user_id,
            provider=settings.llm_provider,
            model=settings.llm_model,
            input_tokens=0,
            output_tokens=0,
            latency_ms=0,
            cell_id=current_cell.id,
            status="rate_limit",
        )
        return None

    mark_llm_call(user_id)
    repo = LlmUsageRepository(session)
    try:
        result = await provider.generate_interpretation(
            intention=intention,
            current_cell=current_cell,
            dice_value=dice_value,
            roll_history=roll_history,
            is_first_roll=is_first_roll,
            reached_goal=reached_goal,
            language=language,
        )
    except LLMTimeoutError:
        await repo.add(
            user_id=user_id,
            provider=settings.llm_provider,
            model=settings.llm_model,
            input_tokens=0,
            output_tokens=0,
            latency_ms=int(settings.llm_timeout_seconds * 1000),
            cell_id=current_cell.id,
            status="timeout",
        )
        return None
    except LLMError:
        await repo.add(
            user_id=user_id,
            provider=settings.llm_provider,
            model=settings.llm_model,
            input_tokens=0,
            output_tokens=0,
            latency_ms=0,
            cell_id=current_cell.id,
            status="error",
        )
        return None

    await repo.add(
        user_id=user_id,
        provider=settings.llm_provider,
        model=result.model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        latency_ms=result.latency_ms,
        cell_id=current_cell.id,
        status="ok",
    )
    return result.text


async def analyze_path(
    *,
    provider: LLMProvider,
    settings: Settings,
    session: AsyncSession,
    user_id: int,
    system: str,
    user_prompt: str,
) -> str | None:
    if not allow_llm_call(user_id, settings.llm_min_interval_seconds):
        logger.info("llm skip rate_limit user={} path_analysis", user_id)
        return None
    mark_llm_call(user_id)
    repo = LlmUsageRepository(session)
    try:
        result = await provider.complete(system, user_prompt, max_tokens=900)
    except LLMTimeoutError:
        await repo.add(
            user_id=user_id,
            provider=settings.llm_provider,
            model=settings.llm_model,
            input_tokens=0,
            output_tokens=0,
            latency_ms=int(settings.llm_timeout_seconds * 1000),
            cell_id=None,
            status="timeout",
        )
        return None
    except LLMError:
        await repo.add(
            user_id=user_id,
            provider=settings.llm_provider,
            model=settings.llm_model,
            input_tokens=0,
            output_tokens=0,
            latency_ms=0,
            cell_id=None,
            status="error",
        )
        return None
    await repo.add(
        user_id=user_id,
        provider=settings.llm_provider,
        model=result.model,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        latency_ms=result.latency_ms,
        cell_id=None,
        status="ok",
    )
    return result.text
