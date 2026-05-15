"""Cliente Anthropic con prompt caching, timeout estricto y fallback graceful."""

from __future__ import annotations

import logging

from anthropic import (
    APIStatusError,
    APITimeoutError,
    AsyncAnthropic,
    RateLimitError,
)

from app.db.repo import Message
from app.prompts.summarizer import SUMMARIZER_SYSTEM, SUMMARIZER_USER_TEMPLATE
from app.services.prompt_builder import conversation_for_summarizer

logger = logging.getLogger(__name__)

FALLBACK_REPLY = (
    "Dame un momento, voy a confirmar algo con el equipo y te escribo en breve."
)


class ClaudeClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        summarizer_model: str,
        timeout_seconds: float = 8.0,
        max_retries: int = 1,
        max_tokens: int = 500,
    ):
        self._client = AsyncAnthropic(
            api_key=api_key, timeout=timeout_seconds, max_retries=max_retries
        )
        self.model = model
        self.summarizer_model = summarizer_model
        self.max_tokens = max_tokens

    async def call(
        self, system_blocks: list[dict], messages: list[dict]
    ) -> str:
        try:
            resp = await self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_blocks,
                messages=messages,
            )
            text_parts = [
                block.text for block in resp.content if getattr(block, "type", None) == "text"
            ]
            return "\n".join(text_parts).strip()
        except APITimeoutError:
            logger.warning("claude_timeout model=%s", self.model)
            return FALLBACK_REPLY + "\n[HANDOFF: ai_timeout]"
        except RateLimitError:
            logger.warning("claude_rate_limit model=%s", self.model)
            return FALLBACK_REPLY + "\n[HANDOFF: ai_rate_limited]"
        except APIStatusError as e:
            logger.exception("claude_status_error status=%s", e.status_code)
            return FALLBACK_REPLY + "\n[HANDOFF: ai_error]"
        except Exception:
            logger.exception("claude_unexpected_error")
            return FALLBACK_REPLY + "\n[HANDOFF: ai_error]"

    async def summarize(self, messages: list[Message]) -> str:
        convo = conversation_for_summarizer(messages)
        try:
            resp = await self._client.messages.create(
                model=self.summarizer_model,
                max_tokens=400,
                system=SUMMARIZER_SYSTEM,
                messages=[
                    {"role": "user", "content": SUMMARIZER_USER_TEMPLATE.format(conversation=convo)}
                ],
            )
            return "\n".join(
                b.text for b in resp.content if getattr(b, "type", None) == "text"
            ).strip()
        except Exception:
            logger.exception("summarizer_failed")
            return ""
