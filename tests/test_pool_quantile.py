import pytest
from httpx import AsyncClient, ASGITransport
import json
from sqlalchemy import text
from app.main import app
from app.api.v1.pool import get_db


@pytest.mark.asyncio
async def test_query_pool_small_dataset(async_test_db):
    session = async_test_db  # use session directly

    # Insert pool into DB
    await session.execute(
        text("INSERT INTO pools (poolID, poolValues) VALUES (:id, :values)"),
        {"id": 1, "values": json.dumps([1,2,3,4,5,6,7,8,9,10])}
    )
    await session.commit()

    async def override_session():
        yield async_test_db

    app.dependency_overrides[get_db] = override_session

    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            payload = {
                "poolID": 1,
                "percentile": 90
            }

            response = await ac.post("/api/quantile", json=payload)
            assert response.status_code == 200
            json_data = response.json()

            assert "quantile" in json_data
            assert "poolValues_count" in json_data
            assert json_data["poolValues_count"] == 10
            assert isinstance(json_data["quantile"], int)
            assert json_data["quantile"] == 9
    finally:
        app.dependency_overrides.clear()



@pytest.mark.asyncio
async def test_query_pool_invalid_percentile(async_test_db):
    async def override_session():
        yield async_test_db

    app.dependency_overrides[get_db] = override_session

    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            payload = {
                "poolID": 1,
                "percentile": 150
            }

            response = await ac.post("/api/quantile", json=payload)
            assert response.status_code == 422
    finally:
        app.dependency_overrides.clear()



@pytest.mark.asyncio
async def test_query_pool_not_found(async_test_db):
    async def override_session():
        yield async_test_db

    app.dependency_overrides[get_db] = override_session

    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            payload = {
                "poolID": 999,
                "percentile": 50
            }

            response = await ac.post("/api/quantile", json=payload)
            assert response.status_code == 400
    finally:
        app.dependency_overrides.clear()
