"""Construye la lista `messages` para Anthropic a partir del lead + historial + nuevo input."""

from __future__ import annotations

from app.db.repo import Lead, Message
from app.services.conversation import ConversationContext


def build_user_messages(
    lead: Lead, context: ConversationContext, new_user_text: str
) -> list[dict]:
    """Lista de mensajes para `messages=` en client.messages.create.

    Estructura:
      - (opcional) Mensaje "user" con resumen previo + estado del lead, prefijado para que
        Claude tenga contexto antes de los turnos verbatim.
      - Turnos verbatim recientes (alternancia user/assistant).
      - Nuevo mensaje del usuario.
    """
    messages: list[dict] = []

    state_block = _lead_state_block(lead, context.summary)
    if state_block:
        messages.append({"role": "user", "content": state_block})
        messages.append({"role": "assistant", "content": "Entendido. Listo para continuar."})

    for msg in context.messages:
        messages.append({"role": _normalize_role(msg.role), "content": msg.content})

    messages.append({"role": "user", "content": new_user_text})
    return messages


def _normalize_role(role: str) -> str:
    return "assistant" if role == "assistant" else "user"


def _lead_state_block(lead: Lead, summary: str | None) -> str:
    """Bloque inicial estilo 'briefing del lead' para que Claude arranque con contexto."""
    facts_str = ""
    if lead.custom_facts:
        facts_str = "\n".join(f"- {k}: {v}" for k, v in lead.custom_facts.items())

    parts = [
        "[CONTEXTO DEL LEAD — uso interno, no respondas a esto, solo úsalo para tu próxima respuesta]",
        f"- subscriber_id: {lead.id}",
        f"- nombre: {lead.first_name or 'desconocido'}",
        f"- país detectado: {lead.country or 'no detectado'}",
        f"- perfil: {lead.profile_axis or 'no detectado'}",
        f"- etapa del funnel: {lead.funnel_stage}",
        f"- producto de interés: {lead.product_interest or 'ninguno aún'}",
        f"- estado del cupón: {lead.coupon_status}",
        f"- cupón ya reactivado por agente: {'sí' if lead.coupon_reactivated_at else 'no'}",
    ]
    if facts_str:
        parts.append(f"\nFacts guardados:\n{facts_str}")
    if summary:
        parts.append(f"\nResumen de la conversación previa:\n{summary}")

    return "\n".join(parts)


def conversation_for_summarizer(messages: list[Message]) -> str:
    """Render plano de mensajes para el prompt del summarizer."""
    lines = []
    for m in messages:
        role = "Lead" if m.role == "user" else "Agente"
        lines.append(f"{role}: {m.content}")
    return "\n".join(lines)
