import os

from app.prompts.system_prompt import build_system_blocks, interpolate


def test_interpolate_replaces_known_keys(business):
    template = "El precio normal es {{prices.shift_full_eur}}€ y con cupón {{prices.shift_coupon_single_eur}}€."
    out = interpolate(template, business)
    assert "1997" in out
    assert "787" in out
    assert "{{" not in out


def test_interpolate_leaves_unknown_keys(business):
    template = "Variable desconocida: {{unknown.var}}"
    out = interpolate(template, business)
    assert "{{unknown.var}}" in out


def test_build_system_blocks_has_two_cached_blocks(business):
    blocks = build_system_blocks(business, os.environ["BRIEF_PATH"])
    assert len(blocks) == 2
    for b in blocks:
        assert b["type"] == "text"
        assert b["cache_control"] == {"type": "ephemeral"}
        assert isinstance(b["text"], str)
        assert len(b["text"]) > 500


def test_meta_rules_block_contains_protocol(business):
    blocks = build_system_blocks(business, os.environ["BRIEF_PATH"])
    meta = blocks[0]["text"]
    assert "REGLAS INVIOLABLES" in meta
    assert "[HANDOFF:" in meta
    assert "[STAGE:" in meta
    assert "[COUPON: reactivate]" in meta
    assert "[REMEMBER:" in meta


def test_knowledge_base_block_has_prices_interpolated(business):
    blocks = build_system_blocks(business, os.environ["BRIEF_PATH"])
    kb = blocks[1]["text"]
    assert "787" in kb
    assert "1997" in kb
    assert "127" in kb
    assert "27" in kb
    assert "{{prices" not in kb


def test_knowledge_base_block_has_links_interpolated(business):
    blocks = build_system_blocks(business, os.environ["BRIEF_PATH"])
    kb = blocks[1]["text"]
    assert business.links.libro_1_checkout in kb
    assert business.links.diagnostico_checkout in kb


def test_business_flat_vars_includes_all_sections(business):
    flat = business.flat_vars()
    assert "prices.shift_coupon_single_eur" in flat
    assert flat["prices.shift_coupon_single_eur"] == 787
    assert "links.shift_checkout" in flat
    assert "contact.whatsapp_human" in flat
    assert "coupon.window_hours" in flat
    assert flat["coupon.window_hours"] == 24
