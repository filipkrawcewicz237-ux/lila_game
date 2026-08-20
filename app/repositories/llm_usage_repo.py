from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import LlmUsage


class LlmUsageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self,
        *,
        user_id: int,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_ms: int,
        cell_id: int | None,
        status: str,
    ) -> LlmUsage:
        row = LlmUsage(
            user_id=user_id,
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
            cell_id=cell_id,
            status=status,
        )
        self.session.add(row)
        await self.session.flush()
        return row
