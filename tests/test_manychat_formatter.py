from app.schemas.manychat import ManyChatAction
from app.services.manychat_formatter import build_response, split_for_whatsapp


def test_short_text_single_chunk():
    chunks = split_for_whatsapp("Hola, ¿cómo estás?")
    assert chunks == ["Hola, ¿cómo estás?"]


def test_paragraphs_split_into_chunks():
    text = "Primer párrafo.\n\nSegundo párrafo.\n\nTercer párrafo."
    chunks = split_for_whatsapp(text, max_chunks=3)
    assert len(chunks) == 3
    assert chunks[0] == "Primer párrafo."


def test_too_many_paragraphs_combines_tail():
    text = "P1.\n\nP2.\n\nP3.\n\nP4.\n\nP5."
    chunks = split_for_whatsapp(text, max_chunks=3)
    assert len(chunks) == 3
    assert "P3" in chunks[2] and "P4" in chunks[2] and "P5" in chunks[2]


def test_long_paragraph_split_by_sentences():
    sentence = "Esta es una oración. " * 100
    chunks = split_for_whatsapp(sentence.strip(), max_chunks=3, max_chars=200)
    assert len(chunks) <= 3
    for c in chunks:
        assert len(c) <= 1024


def test_build_response_includes_actions():
    actions = [
        ManyChatAction(action="add_tag", tag_name="handoff_human"),
        ManyChatAction(action="set_field_value", field_name="funnel_stage", value="handoff"),
    ]
    out = build_response("Te derivo al equipo.", actions)
    assert out.version == "v2"
    assert len(out.content.messages) == 1
    assert out.content.messages[0].text == "Te derivo al equipo."
    assert len(out.content.actions) == 2


def test_build_response_empty_text_fallback():
    out = build_response("", [])
    assert len(out.content.messages) == 1
    assert out.content.messages[0].text == "…"
