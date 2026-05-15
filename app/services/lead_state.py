"""FSM del funnel + guards.

Aplica los markers de Claude validando transiciones y reglas de negocio.
La regla más importante: el cupón se puede reactivar UNA sola vez por lead.
"""

from __future__ import annotations

import aiosqlite

from app.db import repo
from app.db.repo import Lead
from app.schemas.manychat import ManyChatAction

from .marker_parser import ParsedClaudeOutput, ParsedMarker

VALID_STAGES = {
    "cold", "libro_pending", "libro_owned", "diagnostico_pending", "diagnostico_owned",
    "shift_coupon_active", "shift_coupon_expired", "shift_coupon_reactivated",
    "shift_owned", "recode_owned", "won", "lost", "handoff",
}


def can_reactivate_coupon(lead: Lead) -> bool:
    return lead.coupon_reactivated_at is None


async def apply_actions(
    conn: aiosqlite.Connection,
    lead: Lead,
    parsed: ParsedClaudeOutput,
) -> list[ManyChatAction]:
    """Aplica markers a la BD y devuelve la lista de actions ManyChat que se
    deben exportar en la respuesta."""

    manychat_actions: list[ManyChatAction] = []
    lead_updates: dict[str, str] = {}
    facts_to_merge: dict[str, str] = {}

    for marker in parsed.markers:
        actions = await _apply_marker(conn, lead, marker, lead_updates, facts_to_merge)
        manychat_actions.extend(actions)

    if lead_updates:
        await repo.update_lead_fields(conn, lead.id, lead_updates)
    if facts_to_merge:
        await repo.merge_custom_facts(conn, lead.id, facts_to_merge)

    return manychat_actions


async def _apply_marker(
    conn: aiosqlite.Connection,
    lead: Lead,
    marker: ParsedMarker,
    lead_updates: dict[str, str],
    facts_to_merge: dict[str, str],
) -> list[ManyChatAction]:
    actions: list[ManyChatAction] = []

    if marker.kind == "handoff":
        reason = marker.value or "unspecified"
        lead_updates["funnel_stage"] = "handoff"
        lead_updates["handoff_reason"] = reason
        lead_updates["handoff_at"] = "CURRENT_TIMESTAMP_MARK"
        await repo.log_event(conn, lead.id, "handoff", {"reason": reason})
        actions.append(ManyChatAction(action="add_tag", tag_name="handoff_human"))
        actions.append(ManyChatAction(
            action="set_field_value", field_name="handoff_reason", value=reason,
        ))
        actions.append(ManyChatAction(
            action="set_field_value", field_name="funnel_stage", value="handoff",
        ))

    elif marker.kind == "stage":
        stage = marker.value or ""
        if stage in VALID_STAGES:
            lead_updates["funnel_stage"] = stage
            await repo.log_event(conn, lead.id, "stage_change", {"to": stage})
            actions.append(ManyChatAction(
                action="set_field_value", field_name="funnel_stage", value=stage,
            ))

    elif marker.kind == "coupon" and marker.value == "reactivate":
        if can_reactivate_coupon(lead):
            lead_updates["coupon_status"] = "reactivated"
            lead_updates["coupon_reactivated_at"] = "CURRENT_TIMESTAMP_MARK"
            lead_updates["funnel_stage"] = "shift_coupon_reactivated"
            await repo.log_event(conn, lead.id, "coupon_reactivated", {})
            actions.append(ManyChatAction(
                action="set_field_value", field_name="coupon_status", value="reactivated",
            ))
            actions.append(ManyChatAction(
                action="set_field_value", field_name="funnel_stage",
                value="shift_coupon_reactivated",
            ))
        else:
            await repo.log_event(conn, lead.id, "coupon_reactivation_denied",
                                 {"reason": "already_reactivated"})
            actions.append(ManyChatAction(action="add_tag", tag_name="handoff_human"))
            actions.append(ManyChatAction(
                action="set_field_value", field_name="handoff_reason",
                value="coupon_second_reactivation",
            ))

    elif marker.kind == "remember" and marker.key and marker.value:
        facts_to_merge[marker.key] = marker.value
        if marker.key == "country":
            lead_updates["country"] = marker.value
        elif marker.key == "profile_axis":
            lead_updates["profile_axis"] = marker.value
        actions.append(ManyChatAction(
            action="set_field_value", field_name=marker.key, value=marker.value,
        ))

    elif marker.kind == "metric" and marker.key == "objection" and marker.value:
        await repo.log_event(conn, lead.id, "objection_raised", {"category": marker.value})
        actions.append(ManyChatAction(action="add_tag", tag_name=f"obj_{marker.value}"))

    elif marker.kind == "product_interest" and marker.value:
        lead_updates["product_interest"] = marker.value
        await repo.log_event(conn, lead.id, "product_interest", {"product": marker.value})
        actions.append(ManyChatAction(
            action="set_field_value", field_name="product_interest", value=marker.value,
        ))

    return actions


async def finalize_timestamp_marks(conn: aiosqlite.Connection, lead_id: str) -> None:
    """Convierte placeholders CURRENT_TIMESTAMP_MARK a fechas reales.

    Se hace en una segunda pasada porque update_lead_fields usa parámetros
    vinculados (no permite literales SQL como CURRENT_TIMESTAMP).
    """
    await conn.execute(
        """
        UPDATE leads
        SET handoff_at = CASE WHEN handoff_at = 'CURRENT_TIMESTAMP_MARK'
                              THEN CURRENT_TIMESTAMP ELSE handoff_at END,
            coupon_reactivated_at = CASE WHEN coupon_reactivated_at = 'CURRENT_TIMESTAMP_MARK'
                                          THEN CURRENT_TIMESTAMP ELSE coupon_reactivated_at END
        WHERE id = ?
        """,
        (lead_id,),
    )
    await conn.commit()
