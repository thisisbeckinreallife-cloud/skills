"""Crea un lead demo en la BD local para inspección / debug.

Uso: python scripts/seed_demo_lead.py
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.engine import Database
from app.db.migrations import migrate
from app.db import repo


async def main() -> None:
    db_path = os.environ.get("DATABASE_PATH", "./data/setter.db")
    db = Database(db_path)
    await migrate(db)
    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, {
            "subscriber_id": "sub_demo_lead",
            "first_name": "Marta",
            "whatsapp_phone": "+34611222333",
            "country": "ES",
            "profile_axis": "racional",
            "funnel_stage": "diagnostico_owned",
            "coupon_status": "active",
            "product_interest": "shift",
        })
        await repo.merge_custom_facts(conn, lead.id, {
            "dolor_principal": "ansiedad",
            "tiempo_terapia_previa": "6 años",
        })
        await repo.save_message(conn, lead.id, "user", "Acabo de leer mi diagnóstico")
        await repo.save_message(conn, lead.id, "assistant",
                                "Me alegra que te haya servido. Hablemos de The Shift.")
    print(f"OK seeded lead at {db_path}")


if __name__ == "__main__":
    asyncio.run(main())
