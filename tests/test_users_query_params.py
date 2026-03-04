import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_users_with_different_limits(client: AsyncClient):
    """Тест получения списка с разными лимитами"""
    # Создаем 10 пользователей
    for i in range(10):
        user_data = {
            "email": f"limit{i}@example.com",
            "name": f"User {i}",
            "is_active": True
        }
        await client.post("/api/v1/users/", json=user_data)

    # Тестируем разные лимиты
    response = await client.get("/api/v1/users/?skip=0&limit=5")
    assert len(response.json()) == 5

    response = await client.get("/api/v1/users/?skip=0&limit=500")
    assert len(response.json()) >= 10


@pytest.mark.asyncio
async def test_get_users_with_skip(client: AsyncClient):
    """Тест получения списка со смещением"""
    # Создаем 5 пользователей
    for i in range(5):
        user_data = {
            "email": f"skip{i}@example.com",
            "name": f"User {i}",
            "is_active": True
        }
        await client.post("/api/v1/users/", json=user_data)

    # Получаем со смещением
    response = await client.get("/api/v1/users/?skip=3&limit=10")
    assert len(response.json()) == 2  # Должно остаться 2 пользователя


@pytest.mark.asyncio
async def test_get_users_empty_result(client: AsyncClient):
    """Тест получения пустого списка"""
    response = await client.get("/api/v1/users/?skip=100&limit=10")
    assert response.status_code == 200
    assert len(response.json()) == 0
    