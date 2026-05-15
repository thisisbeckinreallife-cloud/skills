import os
import tempfile
from pathlib import Path

import pytest
import pytest_asyncio

os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test-dummy")
os.environ.setdefault("WEBHOOK_SECRET", "test-secret")
os.environ.setdefault("BRIEF_PATH", str(Path(__file__).parent.parent / "content" / "brief.md"))
os.environ.setdefault(
    "BUSINESS_YAML_PATH", str(Path(__file__).parent.parent / "content" / "business.yaml")
)


@pytest.fixture
def tmp_db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass


@pytest_asyncio.fixture
async def db(tmp_db_path):
    from app.db.engine import Database
    from app.db.migrations import migrate

    database = Database(tmp_db_path)
    await migrate(database)
    yield database


@pytest.fixture
def business():
    from app.schemas.business import load_business_config

    return load_business_config(os.environ["BUSINESS_YAML_PATH"])
