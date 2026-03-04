import pytest
import time
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_response_time_create_user(client: AsyncClient):
    """Тест времени ответа при создании пользователя"""
    start_time = time.time()

    user_data = {
        "email": "performance@example.com",
        "name": "Performance Test",
        "is_active": True
    }

    response = await client.post("/api/v1/users/", json=user_data)
    end_time = time.time()

    assert response.status_code == 201
    assert end_time - start_time < 1.0  # Должно быть меньше 1 секунды


@pytest.mark.asyncio
async def test_response_time_get_users(client: AsyncClient):
    """Тест времени ответа при получении списка"""
    # Создаем несколько пользователей
    for i in range(10):
        await client.post("/api/v1/users/", json={
            "email": f"perf{i}@example.com",
            "name": f"User {i}",
            "is_active": True
        })

    start_time = time.time()
    response = await client.get("/api/v1/users/")
    end_time = time.time()

    assert response.status_code == 200
    assert end_time - start_time < 1.0
