from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str
    admin_ids: str = ""
    database_url: str = "sqlite+aiosqlite:///./data/lila.db"
    timezone: str = "Europe/Moscow"
    free_rolls_default: int = 3
    free_rolls_refill_days: int = 7
    reminder_after_hours: int = 24
    default_reminder_hour: int = 10

    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_max_tokens: int = 800
    llm_temperature: float = 0.95
    llm_timeout_seconds: float = 12.0
    llm_min_interval_seconds: float = 3.0
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    admin_digest_hour: int = 9

    @property
    def admin_id_list(self) -> list[int]:
        if not self.admin_ids.strip():
            return []
        return [int(part.strip()) for part in self.admin_ids.split(",") if part.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
