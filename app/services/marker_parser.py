"""Parser de markers que Claude emite al final de cada respuesta.

Protocolo (ver app/prompts/system_prompt.py META_RULES):

    [HANDOFF: reason]           → derivar a humano
    [STAGE: <stage>]            → cambio de funnel_stage
    [COUPON: reactivate]        → reactivar cupón (FSM valida si es legal)
    [REMEMBER: key=value]       → guardar fact en custom_facts (varios permitidos)
    [METRIC: objection=<cat>]   → registrar objeción
    [PRODUCT_INTEREST: <prod>]  → marcar producto de interés
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

MarkerKind = Literal["handoff", "stage", "coupon", "remember", "metric", "product_interest"]

VALID_STAGES = {
    "cold", "libro_pending", "libro_owned", "diagnostico_pending", "diagnostico_owned",
    "shift_coupon_active", "shift_coupon_expired", "shift_coupon_reactivated",
    "shift_owned", "recode_owned", "won", "lost", "handoff",
}
VALID_OBJECTIONS = {"precio", "tiempo", "método", "metodo", "momento", "escepticismo", "otros"}
VALID_PRODUCTS = {"libro1", "libro2", "diagnostico", "shift", "recode"}

MARKER_PATTERN = re.compile(
    r"^\s*\[(HANDOFF|STAGE|COUPON|REMEMBER|METRIC|PRODUCT_INTEREST)\s*:\s*([^\]]+)\]\s*$",
    re.IGNORECASE | re.MULTILINE,
)
INLINE_MARKER_PATTERN = re.compile(
    r"\[(HANDOFF|STAGE|COUPON|REMEMBER|METRIC|PRODUCT_INTEREST)\s*:\s*([^\]]+)\]",
    re.IGNORECASE,
)


@dataclass
class ParsedMarker:
    kind: MarkerKind
    raw_value: str
    key: str | None = None
    value: str | None = None


@dataclass
class ParsedClaudeOutput:
    user_visible_text: str
    markers: list[ParsedMarker] = field(default_factory=list)

    def by_kind(self, kind: MarkerKind) -> list[ParsedMarker]:
        return [m for m in self.markers if m.kind == kind]

    def has(self, kind: MarkerKind) -> bool:
        return any(m.kind == kind for m in self.markers)


def parse(raw_text: str) -> ParsedClaudeOutput:
    """Extrae markers (válidos) y devuelve texto sin ellos.

    - Acepta markers en cualquier parte del texto.
    - Markers con valores inválidos para enums conocidos se descartan silenciosamente
      (Claude a veces alucina valores; mejor ignorar que romper).
    """
    markers: list[ParsedMarker] = []

    for match in INLINE_MARKER_PATTERN.finditer(raw_text):
        kind_raw = match.group(1).lower()
        value_raw = match.group(2).strip()
        parsed_marker = _build_marker(kind_raw, value_raw)
        if parsed_marker is not None:
            markers.append(parsed_marker)

    clean = INLINE_MARKER_PATTERN.sub("", raw_text)
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    return ParsedClaudeOutput(user_visible_text=clean, markers=markers)


def _build_marker(kind_raw: str, value_raw: str) -> ParsedMarker | None:
    kind_map: dict[str, MarkerKind] = {
        "handoff": "handoff", "stage": "stage", "coupon": "coupon",
        "remember": "remember", "metric": "metric", "product_interest": "product_interest",
    }
    kind = kind_map.get(kind_raw)
    if kind is None:
        return None

    if kind == "stage":
        stage = value_raw.lower()
        if stage not in VALID_STAGES:
            return None
        return ParsedMarker(kind="stage", raw_value=value_raw, value=stage)

    if kind == "coupon":
        if value_raw.lower() != "reactivate":
            return None
        return ParsedMarker(kind="coupon", raw_value=value_raw, value="reactivate")

    if kind == "product_interest":
        product = value_raw.lower()
        if product not in VALID_PRODUCTS:
            return None
        return ParsedMarker(kind="product_interest", raw_value=value_raw, value=product)

    if kind == "metric":
        if "=" not in value_raw:
            return None
        key, val = (x.strip() for x in value_raw.split("=", 1))
        if key.lower() == "objection" and val.lower() not in VALID_OBJECTIONS:
            return None
        return ParsedMarker(kind="metric", raw_value=value_raw, key=key.lower(), value=val.lower())

    if kind == "remember":
        if "=" not in value_raw:
            return None
        key, val = (x.strip() for x in value_raw.split("=", 1))
        if not key or not val:
            return None
        return ParsedMarker(kind="remember", raw_value=value_raw, key=key, value=val)

    if kind == "handoff":
        reason = value_raw.strip() or "unspecified"
        return ParsedMarker(kind="handoff", raw_value=value_raw, value=reason)

    return None
