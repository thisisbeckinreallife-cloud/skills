from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class Contact(BaseModel):
    whatsapp_human: str
    telegram: str
    instagram: str
    email_soporte: str | None = None


class Links(BaseModel):
    libro_1_checkout: str
    libro_2_checkout: str
    diagnostico_checkout: str
    shift_checkout: str
    shift_checkout_no_coupon: str | None = None
    recode_checkout: str
    facilitadores: str


class Prices(BaseModel):
    diagnostico_eur: int
    shift_full_eur: int
    shift_coupon_single_eur: int
    shift_coupon_3x_eur: int
    shift_coupon_3x_total_eur: int
    shift_coupon_12x_eur: int
    shift_coupon_12x_total_eur: int
    recode_eur: int
    recode_full_eur: int


class Coupon(BaseModel):
    window_hours: int = 24
    reactivation_limit: int = 1


class Defaults(BaseModel):
    language: str = "es-neutro"
    market_default: str = "ES"
    fallback_human_handoff_message: str


class ClaudeCfg(BaseModel):
    default_model: str = "claude-sonnet-4-6"
    summarizer_model: str = "claude-haiku-4-5"
    max_tokens: int = 500
    timeout_seconds: float = 8.0
    max_retries: int = 1


class ConversationCfg(BaseModel):
    max_turns_verbatim: int = 15
    summarize_threshold: int = 20


class RateLimit(BaseModel):
    messages_per_minute: int = 8


class Whatsapp(BaseModel):
    message_chunk_max_chars: int = 1024
    max_chunks_per_response: int = 3


class BusinessConfig(BaseModel):
    contact: Contact
    links: Links
    prices: Prices
    coupon: Coupon
    defaults: Defaults
    claude: ClaudeCfg = Field(default_factory=ClaudeCfg)
    conversation: ConversationCfg = Field(default_factory=ConversationCfg)
    rate_limit: RateLimit = Field(default_factory=RateLimit)
    whatsapp: Whatsapp = Field(default_factory=Whatsapp)

    def flat_vars(self) -> dict[str, Any]:
        """Devuelve un dict plano para interpolar {{section.key}} en plantillas."""
        out: dict[str, Any] = {}
        for section_name, section in self.model_dump().items():
            if isinstance(section, dict):
                for k, v in section.items():
                    out[f"{section_name}.{k}"] = v
            else:
                out[section_name] = section
        return out


def load_business_config(path: str | Path) -> BusinessConfig:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return BusinessConfig(**raw)


@lru_cache
def get_business_config(path: str) -> BusinessConfig:
    return load_business_config(path)
