import os
import asyncio
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# 在导入应用前设置测试数据库环境变量
TEST_DB_PATH = Path("test_data")
TEST_DB_PATH.mkdir(exist_ok=True)
TEST_DB_URL = f"sqlite+aiosqlite:///{TEST_DB_PATH / 'test.db'}"
os.environ["DATABASE_URL"] = TEST_DB_URL

from app.core import db  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base  # noqa: E402

get_settings.cache_clear()

test_engine = create_async_engine(TEST_DB_URL, future=True)
TestingSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

db.engine = test_engine
db.AsyncSessionLocal = TestingSessionLocal


@pytest.fixture(scope="session", autouse=True)
def event_loop(request):
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()
    if (TEST_DB_PATH / "test.db").exists():
        (TEST_DB_PATH / "test.db").unlink()


@pytest_asyncio.fixture()
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client


