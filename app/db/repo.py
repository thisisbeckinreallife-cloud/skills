import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import aiosqlite


@dataclass
class Lead:
    id: str
    phone: str | None
    first_name: str | None
    country: str | None
    profile_axis: str | None
    funnel_stage: str
    product_interest: str | None
    coupon_status: str
    coupon_emitted_at: datetime | None
    coupon_reactivated_at: datetime | None
    handoff_at: datetime | None
    handoff_reason: str | None
    custom_facts: dict[str, Any]
    entry_channel: str | None
    entry_origin: str | None

    @classmethod
    def from_row(cls, row: aiosqlite.Row) -> "Lead":
        custom_facts_raw = row["custom_facts"] or "{}"
        return cls(
            id=row["id"],
            phone=row["phone"],
            first_name=row["first_name"],
            country=row["country"],
            profile_axis=row["profile_axis"],
            funnel_stage=row["funnel_stage"] or "cold",
            product_interest=row["product_interest"],
            coupon_status=row["coupon_status"] or "never_emitted",
            coupon_emitted_at=row["coupon_emitted_at"],
            coupon_reactivated_at=row["coupon_reactivated_at"],
            handoff_at=row["handoff_at"],
            handoff_reason=row["handoff_reason"],
            custom_facts=json.loads(custom_facts_raw),
            entry_channel=row["entry_channel"],
            entry_origin=row["entry_origin"],
        )


@dataclass
class Message:
    role: str
    content: str
    created_at: str


async def upsert_lead(conn: aiosqlite.Connection, payload: dict[str, Any]) -> Lead:
    """Crea o actualiza el lead a partir del payload de ManyChat."""
    sub_id = payload["subscriber_id"]
    row = await (await conn.execute("SELECT * FROM leads WHERE id = ?", (sub_id,))).fetchone()

    if row is None:
        await conn.execute(
            """
            INSERT INTO leads (id, phone, first_name, funnel_stage, coupon_status,
                               product_interest, country, profile_axis, custom_facts,
                               entry_channel, entry_origin)
            VALUES (?, ?, ?, COALESCE(?, 'cold'), COALESCE(?, 'never_emitted'),
                    ?, ?, ?, '{}', ?, ?)
            """,
            (
                sub_id,
                payload.get("whatsapp_phone"),
                payload.get("first_name"),
                payload.get("funnel_stage"),
                payload.get("coupon_status"),
                payload.get("product_interest"),
                payload.get("country"),
                payload.get("profile_axis"),
                payload.get("entry_channel"),
                payload.get("entry_origin"),
            ),
        )
    else:
        await conn.execute(
            """
            UPDATE leads
            SET phone = COALESCE(?, phone),
                first_name = COALESCE(?, first_name),
                funnel_stage = COALESCE(?, funnel_stage),
                coupon_status = COALESCE(?, coupon_status),
                product_interest = COALESCE(?, product_interest),
                country = COALESCE(?, country),
                profile_axis = COALESCE(?, profile_axis),
                entry_origin = COALESCE(?, entry_origin),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                payload.get("whatsapp_phone"),
                payload.get("first_name"),
                payload.get("funnel_stage"),
                payload.get("coupon_status"),
                payload.get("product_interest"),
                payload.get("country"),
                payload.get("profile_axis"),
                payload.get("entry_origin"),
                sub_id,
            ),
        )
    await conn.commit()

    ig_username = payload.get("ig_username")
    if ig_username:
        await merge_custom_facts(conn, sub_id, {"ig_username": str(ig_username)})

    row = await (await conn.execute("SELECT * FROM leads WHERE id = ?", (sub_id,))).fetchone()
    return Lead.from_row(row)


async def get_lead(conn: aiosqlite.Connection, lead_id: str) -> Lead | None:
    row = await (await conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))).fetchone()
    return Lead.from_row(row) if row else None


async def update_lead_fields(
    conn: aiosqlite.Connection, lead_id: str, fields: dict[str, Any]
) -> None:
    if not fields:
        return
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [lead_id]
    await conn.execute(
        f"UPDATE leads SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        values,
    )
    await conn.commit()


async def merge_custom_facts(
    conn: aiosqlite.Connection, lead_id: str, new_facts: dict[str, str]
) -> None:
    lead = await get_lead(conn, lead_id)
    if lead is None:
        return
    merged = {**lead.custom_facts, **new_facts}
    await conn.execute(
        "UPDATE leads SET custom_facts = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (json.dumps(merged, ensure_ascii=False), lead_id),
    )
    await conn.commit()


async def save_message(
    conn: aiosqlite.Connection, lead_id: str, role: str, content: str, tokens: int = 0
) -> None:
    await conn.execute(
        "INSERT INTO messages (lead_id, role, content, tokens_estimate) VALUES (?, ?, ?, ?)",
        (lead_id, role, content, tokens),
    )
    await conn.commit()


async def load_recent_messages(
    conn: aiosqlite.Connection, lead_id: str, limit: int = 15
) -> list[Message]:
    rows = await (
        await conn.execute(
            "SELECT role, content, created_at FROM messages WHERE lead_id = ? "
            "ORDER BY id DESC LIMIT ?",
            (lead_id, limit),
        )
    ).fetchall()
    return [Message(role=r["role"], content=r["content"], created_at=r["created_at"])
            for r in reversed(rows)]


async def count_messages(conn: aiosqlite.Connection, lead_id: str) -> int:
    row = await (
        await conn.execute("SELECT COUNT(*) AS c FROM messages WHERE lead_id = ?", (lead_id,))
    ).fetchone()
    return row["c"] if row else 0


async def get_summary(conn: aiosqlite.Connection, lead_id: str) -> str | None:
    row = await (
        await conn.execute("SELECT summary_text FROM summaries WHERE lead_id = ?", (lead_id,))
    ).fetchone()
    return row["summary_text"] if row else None


async def upsert_summary(
    conn: aiosqlite.Connection, lead_id: str, summary: str, up_to_message_id: int
) -> None:
    await conn.execute(
        """
        INSERT INTO summaries (lead_id, summary_text, up_to_message_id)
        VALUES (?, ?, ?)
        ON CONFLICT(lead_id) DO UPDATE SET
            summary_text = excluded.summary_text,
            up_to_message_id = excluded.up_to_message_id,
            created_at = CURRENT_TIMESTAMP
        """,
        (lead_id, summary, up_to_message_id),
    )
    await conn.commit()


async def log_event(
    conn: aiosqlite.Connection, lead_id: str, event_type: str, payload: dict[str, Any] | None = None
) -> None:
    await conn.execute(
        "INSERT INTO events (lead_id, event_type, payload) VALUES (?, ?, ?)",
        (lead_id, event_type, json.dumps(payload or {}, ensure_ascii=False)),
    )
    await conn.commit()
