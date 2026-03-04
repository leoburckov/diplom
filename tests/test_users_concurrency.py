import pytest
import asyncio
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_concurrent_user_creation(client: AsyncClient):
    """Тест конкурентного создания пользователей"""

    async def create_user(i):
        user_data = {
            "email": f"concurrent{i}@example.com",
            "name": f"User {i}",
            "is_active": True
        }
        return await client.post("/api/v1/users/", json=user_data)

    # Создаем 5 пользователей одновременно
    tasks = [create_user(i) for i in range(5)]
    responses = await asyncio.gather(*tasks)

    # Проверяем что все успешно созданы
    for response in responses:
        assert response.status_code == 201

    # Проверяем количество
    list_response = await client.get("/api/v1/users/")
    users = list_response.json()
    assert len(users) >= 5


@pytest.mark.asyncio
async def test_sequential_operations(client: AsyncClient):
    """Тест последовательных операций"""
    # Создаем
    create_data = {
        "email": "sequential@example.com",
        "name": "Sequential",
        "is_active": True
    }
    create_resp = await client.post("/api/v1/users/", json=create_data)
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]

    # Получаем
    get_resp = await client.get(f"/api/v1/users/{user_id}")
    assert get_resp.status_code == 200

    # Обновляем
    update_data = {"name": "Updated Sequential"}
    update_resp = await client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Updated Sequential"

    # Удаляем
    delete_resp = await client.delete(f"/api/v1/users/{user_id}")
    assert delete_resp.status_code == 204

    # Проверяем что удален
    check_resp = await client.get(f"/api/v1/users/{user_id}")
    assert check_resp.status_code == 404
