from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import aiosqlite


class Database:
    """Wrapper sencillo sobre aiosqlite con un único archivo SQLite.

    Para escalar: migrar a Postgres reemplazando esta clase por un pool asyncpg.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @asynccontextmanager
    async def connect(self) -> AsyncIterator[aiosqlite.Connection]:
        conn = await aiosqlite.connect(self.path)
        try:
            conn.row_factory = aiosqlite.Row
            await conn.execute("PRAGMA foreign_keys = ON")
            await conn.execute("PRAGMA journal_mode = WAL")
            yield conn
        finally:
            await conn.close()


_db: Database | None = None


def init_db(path: str | Path) -> Database:
    global _db
    _db = Database(path)
    return _db


def get_database() -> Database:
    if _db is None:
        raise RuntimeError("Database not initialized — call init_db(path) first")
    return _db
