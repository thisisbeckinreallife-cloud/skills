import pytest

from app.db import repo
from app.services import lead_state, marker_parser


@pytest.mark.asyncio
async def test_apply_handoff_marker(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {
            "subscriber_id": "sub_1", "whatsapp_phone": "+34666111222", "first_name": "Ana"
        })
        parsed = marker_parser.parse("Texto.\n[HANDOFF: reembolso_o_queja]")
        actions = await lead_state.apply_actions(conn, lead, parsed)
        await lead_state.finalize_timestamp_marks(conn, lead.id)

        updated = await repo.get_lead(conn, "sub_1")

    assert updated.funnel_stage == "handoff"
    assert updated.handoff_reason == "reembolso_o_queja"
    assert any(a.action == "add_tag" and a.tag_name == "handoff_human" for a in actions)


@pytest.mark.asyncio
async def test_apply_stage_marker(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {"subscriber_id": "sub_2"})
        parsed = marker_parser.parse("ok\n[STAGE: diagnostico_owned]")
        actions = await lead_state.apply_actions(conn, lead, parsed)
        updated = await repo.get_lead(conn, "sub_2")
    assert updated.funnel_stage == "diagnostico_owned"
    assert any(
        a.action == "set_field_value" and a.field_name == "funnel_stage"
        and a.value == "diagnostico_owned"
        for a in actions
    )


@pytest.mark.asyncio
async def test_coupon_reactivation_first_time_allowed(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {"subscriber_id": "sub_3"})
        parsed = marker_parser.parse("ok\n[COUPON: reactivate]")
        actions = await lead_state.apply_actions(conn, lead, parsed)
        await lead_state.finalize_timestamp_marks(conn, lead.id)
        updated = await repo.get_lead(conn, "sub_3")

    assert updated.coupon_status == "reactivated"
    assert updated.coupon_reactivated_at is not None
    assert updated.funnel_stage == "shift_coupon_reactivated"
    assert not any(a.tag_name == "handoff_human" for a in actions)


@pytest.mark.asyncio
async def test_coupon_reactivation_second_time_blocks_and_handoffs(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {"subscriber_id": "sub_4"})
        parsed1 = marker_parser.parse("ok\n[COUPON: reactivate]")
        await lead_state.apply_actions(conn, lead, parsed1)
        await lead_state.finalize_timestamp_marks(conn, lead.id)
        lead_after_first = await repo.get_lead(conn, "sub_4")

        parsed2 = marker_parser.parse("ok\n[COUPON: reactivate]")
        actions = await lead_state.apply_actions(conn, lead_after_first, parsed2)
        updated = await repo.get_lead(conn, "sub_4")

    assert updated.coupon_status == "reactivated"
    assert any(a.tag_name == "handoff_human" for a in actions)
    assert any(
        a.field_name == "handoff_reason" and a.value == "coupon_second_reactivation"
        for a in actions
    )


@pytest.mark.asyncio
async def test_remember_marker_merges_facts(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {"subscriber_id": "sub_5"})
        parsed = marker_parser.parse(
            "ok\n[REMEMBER: country=MX]\n[REMEMBER: profile_axis=espiritual]\n"
            "[REMEMBER: dolor_principal=insomnio]"
        )
        await lead_state.apply_actions(conn, lead, parsed)
        updated = await repo.get_lead(conn, "sub_5")

    assert updated.country == "MX"
    assert updated.profile_axis == "espiritual"
    assert updated.custom_facts["dolor_principal"] == "insomnio"
    assert updated.custom_facts["country"] == "MX"


@pytest.mark.asyncio
async def test_metric_objection_creates_event(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {"subscriber_id": "sub_6"})
        parsed = marker_parser.parse("ok\n[METRIC: objection=precio]")
        actions = await lead_state.apply_actions(conn, lead, parsed)

        events = await (await conn.execute(
            "SELECT event_type, payload FROM events WHERE lead_id = ?", ("sub_6",)
        )).fetchall()

    assert any("objection_raised" == e["event_type"] for e in events)
    assert any(a.tag_name == "obj_precio" for a in actions)


@pytest.mark.asyncio
async def test_product_interest_marker(db):
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {"subscriber_id": "sub_7"})
        parsed = marker_parser.parse("ok\n[PRODUCT_INTEREST: diagnostico]")
        await lead_state.apply_actions(conn, lead, parsed)
        updated = await repo.get_lead(conn, "sub_7")
    assert updated.product_interest == "diagnostico"
