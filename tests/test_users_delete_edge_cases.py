import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_delete_user_invalid_uuid(client: AsyncClient):
    """Тест удаления пользователя с невалидным UUID"""
    response = await client.delete("/api/v1/users/not-a-uuid")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_delete_user_and_check_list(client: AsyncClient):
    """Тест удаления и проверки списка"""
    # Создаем пользователя
    user_data = {
        "email": "listcheck@example.com",
        "name": "List Check",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]

    # Проверяем что он в списке
    list_before = await client.get("/api/v1/users/")
    assert user_id in [u["id"] for u in list_before.json()]

    # Удаляем
    await client.delete(f"/api/v1/users/{user_id}")

    # Проверяем что его нет в списке
    list_after = await client.get("/api/v1/users/")
    assert user_id not in [u["id"] for u in list_after.json()]
