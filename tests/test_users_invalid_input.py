import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_users_invalid_limit_value(client: AsyncClient):
    """Тест получения списка с невалидным значением limit"""
    response = await client.get("/api/v1/users/?limit=abc")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_users_invalid_skip_value(client: AsyncClient):
    """Тест получения списка с невалидным значением skip"""
    response = await client.get("/api/v1/users/?skip=abc&limit=10")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_user_with_extra_fields(client: AsyncClient):
    """Тест создания пользователя с лишними полями"""
    user_data = {
        "email": "extra@example.com",
        "name": "Extra Fields",
        "is_active": True,
        "extra_field": "should be ignored",
        "another_extra": 123
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    # Лишние поля должны игнорироваться
    assert "extra_field" not in response.json()
    