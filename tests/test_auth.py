# tests/test_auth.py

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture(scope="session")
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c


async def test_register(client):
    response = await client.post(
        "/auth/register",
        json={
            "email": "testuser99@gmail.com",
            "full_name": "test user",
            "password": "secret123",
        },
    )
    assert response.status_code in [201, 400]


async def test_register_duplicate_email(client):
    await client.post(
        "/auth/register",
        json={
            "email": "duplicate99@gmail.com",
            "full_name": "test user",
            "password": "secret123",
        },
    )
    response = await client.post(
        "/auth/register",
        json={
            "email": "duplicate99@gmail.com",
            "full_name": "test user",
            "password": "secret123",
        },
    )
    assert response.status_code == 400


async def test_login_success(client):
    response = await client.post(
        "/auth/login", json={"email": "user@exam.com", "password": "string"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_login_wrong_password(client):
    response = await client.post(
        "/auth/login", json={"email": "user@exam.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401


async def test_login_wrong_email(client):
    response = await client.post(
        "/auth/login", json={"email": "notexist@gmail.com", "password": "secret123"}
    )
    assert response.status_code == 401
