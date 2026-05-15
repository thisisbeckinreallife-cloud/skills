"""Memoria multi-turno: carga histórico + summary previo, programa resumen async cuando crece."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

import aiosqlite

from app.db.engine import Database
from app.db import repo
from app.db.repo import Message

logger = logging.getLogger(__name__)


@dataclass
class ConversationContext:
    summary: str | None
    messages: list[Message]


async def load_context(
    conn: aiosqlite.Connection, lead_id: str, max_recent: int = 15
) -> ConversationContext:
    summary = await repo.get_summary(conn, lead_id)
    messages = await repo.load_recent_messages(conn, lead_id, limit=max_recent)
    return ConversationContext(summary=summary, messages=messages)


async def save_turn(
    conn: aiosqlite.Connection, lead_id: str, user_text: str, assistant_text: str
) -> None:
    await repo.save_message(conn, lead_id, "user", user_text, tokens=_estimate_tokens(user_text))
    await repo.save_message(
        conn, lead_id, "assistant", assistant_text, tokens=_estimate_tokens(assistant_text)
    )


async def maybe_schedule_summarize(
    db: Database, lead_id: str, threshold: int, summarizer
) -> None:
    """Si hay > threshold mensajes, dispara summarize_old en background.

    `summarizer` es un callable async (msgs: list[Message]) -> str.
    """
    async with db.connect() as conn:
        count = await repo.count_messages(conn, lead_id)
    if count <= threshold:
        return

    async def _run():
        try:
            await _summarize_old(db, lead_id, threshold, summarizer)
        except Exception:
            logger.exception("summarize_failed lead=%s", lead_id)

    asyncio.create_task(_run())


async def _summarize_old(
    db: Database, lead_id: str, keep_recent: int, summarizer
) -> None:
    async with db.connect() as conn:
        rows = await (
            await conn.execute(
                "SELECT id, role, content FROM messages WHERE lead_id = ? ORDER BY id ASC",
                (lead_id,),
            )
        ).fetchall()

    if len(rows) <= keep_recent:
        return

    to_summarize = rows[:-keep_recent]
    up_to_id = to_summarize[-1]["id"]
    msgs = [Message(role=r["role"], content=r["content"], created_at="") for r in to_summarize]

    summary_text = await summarizer(msgs)

    async with db.connect() as conn:
        await repo.upsert_summary(conn, lead_id, summary_text, up_to_id)


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)
