from .engine import Database

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id TEXT PRIMARY KEY,
    phone TEXT,
    first_name TEXT,
    country TEXT,
    profile_axis TEXT,
    funnel_stage TEXT DEFAULT 'cold',
    product_interest TEXT,
    coupon_status TEXT DEFAULT 'never_emitted',
    coupon_emitted_at TIMESTAMP,
    coupon_reactivated_at TIMESTAMP,
    handoff_at TIMESTAMP,
    handoff_reason TEXT,
    custom_facts TEXT DEFAULT '{}',
    entry_channel TEXT,
    entry_origin TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id TEXT NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    tokens_estimate INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS summaries (
    lead_id TEXT PRIMARY KEY REFERENCES leads(id) ON DELETE CASCADE,
    summary_text TEXT NOT NULL,
    up_to_message_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id TEXT NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    payload TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_messages_lead ON messages(lead_id, created_at);
CREATE INDEX IF NOT EXISTS idx_events_lead ON events(lead_id, created_at);
CREATE INDEX IF NOT EXISTS idx_leads_stage ON leads(funnel_stage);
"""


async def migrate(db: Database) -> None:
    async with db.connect() as conn:
        for stmt in [s.strip() for s in SCHEMA.split(";") if s.strip()]:
            await conn.execute(stmt)
        await conn.commit()
