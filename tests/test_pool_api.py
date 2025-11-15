import pytest
from pytest_asyncio import fixture
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.api.v1.pool import get_db

@pytest.mark.asyncio
async def test_create_pool(async_test_db):
    pool_data = {
        "poolID": 1,
        "poolValues": [1, 2]
    }
    
    async def test_session():
        yield async_test_db
    
    app.dependency_overrides[get_db] = test_session
    
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 200
            assert response.json()["status"] == "created"
            assert response.json()["poolID"] == pool_data["poolID"]
    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_update_pool(async_test_db):
    pool_data = {
        "poolID": 2,
        "poolValues": [5, 6]
    }
    
    async def test_session():
        yield async_test_db
    
    app.dependency_overrides[get_db] = test_session
    
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            # First, create the pool
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 200
            assert response.json()["status"] == "created"
            assert response.json()["poolID"] == pool_data["poolID"]

            # Now, update the pool
            pool_data["poolValues"] = [7.0, 8.0]
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 200
            assert response.json()["status"] == "updated"
            assert response.json()["poolID"] == pool_data["poolID"]
    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_create_pool_with_invalid_values(async_test_db):
    # Negative value in poolValues
    pool_data = {
        "poolID": 3,
        "poolValues": [1, -2, 3]
    }
    
    async def test_session():
        yield async_test_db
    
    app.dependency_overrides[get_db] = test_session
    
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 422
            assert "must contain only positive integers" in response.text
    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_create_pool_with_existing_id(async_test_db):
    pool_data = {
        "poolID": 6,
        "poolValues": [1, 2]
    }
    
    async def test_session():
        yield async_test_db
    
    app.dependency_overrides[get_db] = test_session
    
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            # Create
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 200
            assert response.json()["status"] == "created"

            # Try to create again with same ID (should update, not error)
            pool_data["poolValues"] = [3.0, 4.0]
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 200
            assert response.json()["status"] == "updated"
    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_create_pool_with_string_poolValues(async_test_db):
    # More than 100 values
    pool_data = {
        "poolID": 5,
        "poolValues": ["a", "b", "c"]
    }
    
    async def test_session():
        yield async_test_db
    
    app.dependency_overrides[get_db] = test_session
    
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 422
            assert "Input should be a valid integer, unable to parse string as an integer" in response.text
    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_create_pool_with_empty_poolValues(async_test_db):
    # More than 100 values
    pool_data = {
        "poolID": 7,
        "poolValues": []
    }
    
    async def test_session():
        yield async_test_db
    
    app.dependency_overrides[get_db] = test_session
    
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            response = await ac.post("/api/pool", json=pool_data)
            assert response.status_code == 422
            assert "poolValues must not be empty" in response.text
    finally:
        app.dependency_overrides.clear()
