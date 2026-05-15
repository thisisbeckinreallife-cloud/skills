import pytest

from app.db import repo
from app.services import conversation


@pytest.mark.asyncio
async def test_load_context_returns_recent_messages(db):
    async with db.connect() as conn:
        await repo.upsert_lead(conn, {"subscriber_id": "sub_conv"})
        for i in range(5):
            await repo.save_message(conn, "sub_conv", "user", f"msg {i}")
            await repo.save_message(conn, "sub_conv", "assistant", f"reply {i}")

        ctx = await conversation.load_context(conn, "sub_conv", max_recent=10)

    assert len(ctx.messages) == 10
    assert ctx.messages[0].content == "msg 0"
    assert ctx.messages[-1].content == "reply 4"
    assert ctx.summary is None


@pytest.mark.asyncio
async def test_summarize_kicks_in_when_threshold_exceeded(db):
    async with db.connect() as conn:
        await repo.upsert_lead(conn, {"subscriber_id": "sub_sum"})
        for i in range(30):
            await repo.save_message(conn, "sub_sum", "user", f"msg {i}")
            await repo.save_message(conn, "sub_sum", "assistant", f"reply {i}")

    async def fake_summarizer(messages):
        return f"resumen de {len(messages)} mensajes"

    await conversation._summarize_old(db, "sub_sum", keep_recent=15, summarizer=fake_summarizer)

    async with db.connect() as conn:
        summary = await repo.get_summary(conn, "sub_sum")
    assert summary is not None
    assert "resumen de" in summary


@pytest.mark.asyncio
async def test_save_turn_persists_both_messages(db):
    async with db.connect() as conn:
        await repo.upsert_lead(conn, {"subscriber_id": "sub_turn"})
        await conversation.save_turn(conn, "sub_turn", "hola", "qué tal")
        msgs = await repo.load_recent_messages(conn, "sub_turn", limit=10)
    assert len(msgs) == 2
    assert msgs[0].role == "user"
    assert msgs[0].content == "hola"
    assert msgs[1].role == "assistant"
    assert msgs[1].content == "qué tal"
