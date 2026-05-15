"""E2E test del webhook con Anthropic mockeado via respx."""

import os
from unittest.mock import patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient


@pytest_asyncio.fixture
async def app_with_db(tmp_db_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", tmp_db_path)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    monkeypatch.setenv("WEBHOOK_SECRET", "test-secret")

    from app.config import get_settings
    from app.deps import (
        get_business as gb,
        get_claude_client as gc,
        get_rate_limiter as gr,
    )
    get_settings.cache_clear()
    gb.cache_clear()
    gc.cache_clear()
    gr.cache_clear()

    from app.db.engine import init_db
    from app.db.migrations import migrate

    db = init_db(tmp_db_path)
    await migrate(db)

    from app import main

    yield main.app


async def _post_webhook(app, body: dict, secret: str = "test-secret"):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.post(
            "/webhook/manychat",
            json=body,
            headers={"X-Webhook-Secret": secret},
        )


@pytest.mark.asyncio
async def test_health_endpoint(app_with_db):
    transport = ASGITransport(app=app_with_db)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_webhook_rejects_bad_secret(app_with_db):
    body = {"subscriber_id": "sub_test", "last_input_text": "hola"}
    r = await _post_webhook(app_with_db, body, secret="wrong")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_webhook_full_flow_with_handoff(app_with_db):
    body = {
        "subscriber_id": "sub_test_1",
        "first_name": "Ana",
        "whatsapp_phone": "+34611222333",
        "last_input_text": "Quiero un reembolso ya mismo",
    }

    async def fake_call(self, system_blocks, messages):
        return (
            "Te entiendo. El equipo te va a contactar en 24-48h para gestionarlo.\n"
            "[HANDOFF: reembolso_o_queja]\n[METRIC: objection=otros]"
        )

    with patch("app.services.claude_client.ClaudeClient.call", new=fake_call):
        r = await _post_webhook(app_with_db, body)

    assert r.status_code == 200, r.text
    data = r.json()
    assert data["version"] == "v2"
    assert len(data["content"]["messages"]) >= 1
    text = data["content"]["messages"][0]["text"]
    assert "[HANDOFF" not in text
    assert "reembolso" in text.lower() or "equipo" in text.lower()

    actions = data["content"]["actions"]
    assert any(a["action"] == "add_tag" and a["tag_name"] == "handoff_human" for a in actions)
    assert any(
        a["action"] == "set_field_value" and a["field_name"] == "handoff_reason"
        for a in actions
    )


@pytest.mark.asyncio
async def test_webhook_persists_messages_and_state(app_with_db, tmp_db_path):
    body = {
        "subscriber_id": "sub_persist",
        "first_name": "Marta",
        "last_input_text": "Acabo de leer el libro y quiero saber más",
    }

    async def fake_call(self, system_blocks, messages):
        return (
            "Perfecto Marta, el siguiente paso es el Diagnóstico Profundo de 127€.\n"
            "[STAGE: libro_owned]\n[PRODUCT_INTEREST: diagnostico]"
        )

    with patch("app.services.claude_client.ClaudeClient.call", new=fake_call):
        r = await _post_webhook(app_with_db, body)

    assert r.status_code == 200

    import aiosqlite
    async with aiosqlite.connect(tmp_db_path) as conn:
        conn.row_factory = aiosqlite.Row
        leads = await (await conn.execute("SELECT * FROM leads WHERE id = ?", ("sub_persist",))).fetchall()
        msgs = await (await conn.execute(
            "SELECT role, content FROM messages WHERE lead_id = ? ORDER BY id", ("sub_persist",)
        )).fetchall()

    assert len(leads) == 1
    assert leads[0]["funnel_stage"] == "libro_owned"
    assert leads[0]["product_interest"] == "diagnostico"
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert msgs[1]["role"] == "assistant"
    assert "Diagnóstico" in msgs[1]["content"]


@pytest.mark.asyncio
async def test_webhook_rejects_empty_message(app_with_db):
    body = {"subscriber_id": "sub_empty", "last_input_text": "   "}
    r = await _post_webhook(app_with_db, body)
    assert r.status_code == 200
    data = r.json()
    assert "texto" in data["content"]["messages"][0]["text"].lower()


@pytest.mark.asyncio
async def test_webhook_accepts_instagram_payload(app_with_db, tmp_db_path):
    """Instagram payload no tiene whatsapp_phone, tiene ig_username."""
    body = {
        "subscriber_id": "ig_sub_xyz",
        "first_name": "Lucia",
        "ig_username": "lucia.travels",
        "last_input_text": "Hola, te escribo por IG",
        "entry_channel": "instagram",
    }

    async def fake_call(self, system_blocks, messages):
        return "Hola Lucia, soy el asistente de Lara Lawn. ¿En qué te ayudo?\n[STAGE: cold]"

    with patch("app.services.claude_client.ClaudeClient.call", new=fake_call):
        r = await _post_webhook(app_with_db, body)

    assert r.status_code == 200, r.text

    import aiosqlite
    async with aiosqlite.connect(tmp_db_path) as conn:
        conn.row_factory = aiosqlite.Row
        row = await (await conn.execute(
            "SELECT entry_channel, custom_facts FROM leads WHERE id = ?", ("ig_sub_xyz",)
        )).fetchone()

    assert row["entry_channel"] == "instagram"
    assert "lucia.travels" in row["custom_facts"]


@pytest.mark.asyncio
async def test_webhook_does_not_include_markers_in_user_text(app_with_db):
    body = {"subscriber_id": "sub_marker", "last_input_text": "hola"}

    async def fake_call(self, system_blocks, messages):
        return (
            "Hola, soy el asistente.\n"
            "[STAGE: cold]\n[REMEMBER: profile_axis=racional]"
        )

    with patch("app.services.claude_client.ClaudeClient.call", new=fake_call):
        r = await _post_webhook(app_with_db, body)

    text = r.json()["content"]["messages"][0]["text"]
    for marker in ["[STAGE:", "[REMEMBER:", "[HANDOFF:", "[COUPON:", "[METRIC:", "[PRODUCT_INTEREST:"]:
        assert marker not in text
