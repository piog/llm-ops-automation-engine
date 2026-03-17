from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "llm-ops-automation-engine"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    auto_approval_confidence_threshold: float = 0.90
    manual_approval_confidence_threshold: float = 0.70

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


@lru_cache
def get_settings() -> Settings:
    return Settings()
