import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_update_user_all_fields_at_once(client: AsyncClient):
    """Тест обновления всех полей одновременно"""
    # Создаем пользователя
    user_data = {
        "email": "allfields@example.com",
        "name": "Before",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]

    # Обновляем все
    update_data = {
        "email": "newemail@example.com",
        "name": "After",
        "is_active": False
    }
    response = await client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["email"] == "newemail@example.com"
    assert data["name"] == "After"
    assert data["is_active"] is False


@pytest.mark.asyncio
async def test_update_user_same_data(client: AsyncClient):
    """Тест обновления с теми же данными"""
    # Создаем пользователя
    user_data = {
        "email": "samedata@example.com",
        "name": "Same Data",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]

    # Обновляем с теми же данными
    response = await client.put(f"/api/v1/users/{user_id}", json=user_data)
    assert response.status_code == 200

    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["name"] == user_data["name"]
    assert data["is_active"] == user_data["is_active"]
    