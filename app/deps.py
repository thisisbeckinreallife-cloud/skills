"""Dependency injection: settings, db, business config, claude client, rate limiter."""

from __future__ import annotations

from functools import lru_cache

from app.config import Settings, get_settings
from app.db.engine import Database, get_database
from app.schemas.business import BusinessConfig, load_business_config
from app.services.claude_client import ClaudeClient
from app.services.rate_limit import RateLimiter


@lru_cache
def get_business() -> BusinessConfig:
    settings = get_settings()
    return load_business_config(settings.business_yaml_path)


@lru_cache
def get_claude_client() -> ClaudeClient:
    settings = get_settings()
    business = get_business()
    return ClaudeClient(
        api_key=settings.anthropic_api_key,
        model=settings.claude_model,
        summarizer_model=settings.summarizer_model,
        timeout_seconds=business.claude.timeout_seconds,
        max_retries=business.claude.max_retries,
        max_tokens=business.claude.max_tokens,
    )


@lru_cache
def get_rate_limiter() -> RateLimiter:
    settings = get_settings()
    return RateLimiter(max_per_minute=settings.rate_limit_per_min)


def get_db() -> Database:
    return get_database()


__all__ = [
    "Settings",
    "get_settings",
    "get_business",
    "get_claude_client",
    "get_rate_limiter",
    "get_db",
]
