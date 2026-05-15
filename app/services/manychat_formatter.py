"""Convierte texto de Claude → payload Dynamic Block v2 de ManyChat (mensajes + acciones)."""

from __future__ import annotations

from app.schemas.manychat import (
    DynamicBlockContent,
    DynamicBlockOut,
    ManyChatAction,
    TextMessageOut,
)


def split_for_whatsapp(text: str, max_chunks: int = 3, max_chars: int = 1024) -> list[str]:
    """Divide texto en mensajes cortos para WhatsApp (1..max_chunks).

    Estrategia:
      1. Split por dobles saltos de línea (párrafos). Si hay 1 solo párrafo y cabe en
         max_chars → un solo chunk.
      2. Si algún párrafo supera max_chars → cortar por puntos.
      3. Garantizar siempre ≤ max_chunks (último chunk concatena el resto).

    En WhatsApp, varios mensajes cortos se sienten más naturales que un muro de texto,
    así que dividimos por párrafos aunque todo el texto cupiera en uno solo.
    """
    text = text.strip()
    if not text:
        return [""]

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if len(paragraphs) == 1 and len(paragraphs[0]) <= max_chars:
        return paragraphs

    chunks: list[str] = []
    for p in paragraphs:
        if len(p) <= max_chars:
            chunks.append(p)
        else:
            chunks.extend(_split_long(p, max_chars))

    if len(chunks) <= max_chunks:
        return chunks

    head = chunks[: max_chunks - 1]
    tail = "\n\n".join(chunks[max_chunks - 1 :])
    if len(tail) > max_chars:
        tail = tail[: max_chars - 1] + "…"
    return [*head, tail]


def _split_long(text: str, max_chars: int) -> list[str]:
    out: list[str] = []
    sentences = text.replace("! ", "!|").replace("? ", "?|").replace(". ", ".|").split("|")
    buf = ""
    for s in sentences:
        if len(buf) + len(s) + 1 <= max_chars:
            buf = (buf + " " + s).strip() if buf else s
        else:
            if buf:
                out.append(buf)
            if len(s) <= max_chars:
                buf = s
            else:
                out.extend(s[i : i + max_chars] for i in range(0, len(s), max_chars))
                buf = ""
    if buf:
        out.append(buf)
    return out


def build_response(
    user_visible_text: str,
    actions: list[ManyChatAction],
    max_chunks: int = 3,
    max_chars: int = 1024,
) -> DynamicBlockOut:
    chunks = split_for_whatsapp(user_visible_text, max_chunks=max_chunks, max_chars=max_chars)
    messages = [TextMessageOut(text=c) for c in chunks if c]
    if not messages:
        messages = [TextMessageOut(text="…")]
    return DynamicBlockOut(content=DynamicBlockContent(messages=messages, actions=actions))
