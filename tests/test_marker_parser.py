import pytest

from app.services.marker_parser import parse


def test_no_markers_returns_clean_text():
    raw = "Hola, ¿qué necesitas hoy?"
    result = parse(raw)
    assert result.user_visible_text == raw
    assert result.markers == []


def test_handoff_marker_extracted_and_stripped():
    raw = "Te derivo con el equipo.\n[HANDOFF: reembolso_o_queja]"
    result = parse(raw)
    assert result.user_visible_text == "Te derivo con el equipo."
    assert result.has("handoff")
    assert result.by_kind("handoff")[0].value == "reembolso_o_queja"


def test_stage_marker_valid():
    raw = "Perfecto.\n[STAGE: shift_coupon_active]"
    result = parse(raw)
    stages = result.by_kind("stage")
    assert len(stages) == 1
    assert stages[0].value == "shift_coupon_active"


def test_stage_marker_invalid_value_dropped():
    raw = "Hola.\n[STAGE: estado_inventado]"
    result = parse(raw)
    assert result.by_kind("stage") == []
    assert result.user_visible_text == "Hola."


def test_coupon_reactivate_valid():
    raw = "Te lo reactivo.\n[COUPON: reactivate]"
    result = parse(raw)
    coupons = result.by_kind("coupon")
    assert len(coupons) == 1
    assert coupons[0].value == "reactivate"


def test_coupon_invalid_value_dropped():
    raw = "Texto.\n[COUPON: cancel]"
    result = parse(raw)
    assert result.by_kind("coupon") == []


def test_remember_marker_kv():
    raw = "Anotado.\n[REMEMBER: country=ES]\n[REMEMBER: profile_axis=racional]"
    result = parse(raw)
    remembered = result.by_kind("remember")
    assert len(remembered) == 2
    facts = {m.key: m.value for m in remembered}
    assert facts == {"country": "ES", "profile_axis": "racional"}


def test_remember_malformed_dropped():
    raw = "Texto.\n[REMEMBER: sin_igual]\n[REMEMBER: =]"
    result = parse(raw)
    assert result.by_kind("remember") == []


def test_metric_objection_valid():
    raw = "Te entiendo.\n[METRIC: objection=precio]"
    result = parse(raw)
    metrics = result.by_kind("metric")
    assert len(metrics) == 1
    assert metrics[0].key == "objection"
    assert metrics[0].value == "precio"


def test_metric_objection_invalid_category_dropped():
    raw = "Texto.\n[METRIC: objection=lol_inventado]"
    result = parse(raw)
    assert result.by_kind("metric") == []


def test_product_interest_valid():
    raw = "Te enlazo.\n[PRODUCT_INTEREST: shift]"
    result = parse(raw)
    products = result.by_kind("product_interest")
    assert products[0].value == "shift"


def test_product_interest_invalid_dropped():
    raw = "Texto.\n[PRODUCT_INTEREST: nada]"
    result = parse(raw)
    assert result.by_kind("product_interest") == []


def test_multiple_markers_mixed():
    raw = (
        "Hola, perfecto.\n"
        "[STAGE: diagnostico_owned]\n"
        "[PRODUCT_INTEREST: shift]\n"
        "[REMEMBER: dolor_principal=ansiedad]\n"
        "[METRIC: objection=precio]"
    )
    result = parse(raw)
    assert result.user_visible_text == "Hola, perfecto."
    assert result.has("stage")
    assert result.has("product_interest")
    assert result.has("remember")
    assert result.has("metric")


def test_marker_case_insensitive():
    raw = "Texto.\n[handoff: crisis]"
    result = parse(raw)
    assert result.has("handoff")
    assert result.by_kind("handoff")[0].value == "crisis"


def test_inline_marker_in_middle_of_text_stripped():
    raw = "Inicio.[STAGE: cold]Resto del mensaje."
    result = parse(raw)
    assert "[STAGE:" not in result.user_visible_text
    assert result.has("stage")


def test_excess_blank_lines_collapsed():
    raw = "Mensaje.\n\n\n\n[STAGE: cold]\n\n\n"
    result = parse(raw)
    assert result.user_visible_text == "Mensaje."


def test_unknown_marker_kind_left_intact():
    raw = "Texto.\n[UNKNOWN: foo]"
    result = parse(raw)
    assert "[UNKNOWN: foo]" in result.user_visible_text
    assert result.markers == []


def test_handoff_with_empty_reason():
    raw = "Texto.\n[HANDOFF: ]"
    result = parse(raw)
    handoffs = result.by_kind("handoff")
    assert len(handoffs) == 1
    assert handoffs[0].value == "unspecified"


def test_stage_handoff_value_valid():
    raw = "Texto.\n[STAGE: handoff]"
    result = parse(raw)
    assert result.by_kind("stage")[0].value == "handoff"


def test_metric_method_accent_variants():
    for variant in ["método", "metodo"]:
        raw = f"Texto.\n[METRIC: objection={variant}]"
        result = parse(raw)
        assert result.by_kind("metric")[0].value == variant


@pytest.mark.parametrize("stage", [
    "cold", "libro_pending", "libro_owned", "diagnostico_pending", "diagnostico_owned",
    "shift_coupon_active", "shift_coupon_expired", "shift_coupon_reactivated",
    "shift_owned", "recode_owned", "won", "lost",
])
def test_all_valid_stages_accepted(stage):
    raw = f"Hola.\n[STAGE: {stage}]"
    result = parse(raw)
    assert result.by_kind("stage")[0].value == stage
