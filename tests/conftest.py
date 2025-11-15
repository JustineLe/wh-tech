import pytest
from pytest_asyncio import fixture
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from app.main import app
from app.db.session import AsyncSessionLocal
from app.api.v1.pool import get_db

# Use SQLite for testing - simple and reliable for unit tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@fixture(scope="function")
async def async_test_db():
    """Create an in-memory SQLite database for testing."""
    engine = create_async_engine(TEST_DATABASE_URL, future=True, echo=False)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS pools (
                poolID INTEGER PRIMARY KEY,
                poolValues JSON NOT NULL
            )
        """))
    
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    # yield async_session

    async with async_session() as session:
        yield session

    # Clean up: delete all records after each test
    async with engine.begin() as conn:
        await conn.execute(text("DELETE FROM pools"))
    
    await engine.dispose()

@fixture(scope="function")
async def client(async_test_db):
    """Create FastAPI test client with DB override."""
    async def override_get_db():
        yield async_test_db

    app.dependency_overrides[get_db] = override_get_db

    from httpx import AsyncClient, ASGITransport
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
