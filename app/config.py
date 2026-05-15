from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: str = Field(..., description="Anthropic API key")
    webhook_secret: str = Field(..., description="Shared secret with ManyChat External Request")

    claude_model: str = "claude-sonnet-4-6"
    summarizer_model: str = "claude-haiku-4-5"

    database_path: str = "./data/setter.db"
    brief_path: str = "./content/brief.md"
    business_yaml_path: str = "./content/business.yaml"
    testimonials_yaml_path: str = "./content/testimonials.yaml"

    rate_limit_per_min: int = 8
    log_level: str = "INFO"

    @property
    def database_url(self) -> str:
        return f"sqlite+aiosqlite:///{self.database_path}"

    @property
    def database_file(self) -> Path:
        return Path(self.database_path).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
