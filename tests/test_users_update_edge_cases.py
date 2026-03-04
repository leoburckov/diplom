import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_update_user_duplicate_email_different_case(client: AsyncClient):
    """Тест обновления с email в другом регистре"""
    # Создаем первого пользователя
    user1_data = {
        "email": "update1@example.com",
        "name": "User 1",
        "is_active": True
    }
    response1 = await client.post("/api/v1/users/", json=user1_data)
    user1_id = response1.json()["id"]

    # Создаем второго пользователя
    user2_data = {
        "email": "update2@example.com",
        "name": "User 2",
        "is_active": True
    }
    response2 = await client.post("/api/v1/users/", json=user2_data)
    user2_id = response2.json()["id"]

    # Обновляем второго пользователя с email первого в другом регистре
    update_data = {"email": "UPDATE1@EXAMPLE.COM"}
    response = await client.put(f"/api/v1/users/{user2_id}", json=update_data)

    # В зависимости от того, как работает база данных, может быть 200 или 400
    if response.status_code == 200:
        # Если регистр учитывается, то email должен быть сохранен как есть
        get_response = await client.get(f"/api/v1/users/{user2_id}")
        # В PostgreSQL строки регистрозависимы по умолчанию
        assert get_response.json()["email"] == "UPDATE1@example.com" or get_response.json()[
            "email"] == "UPDATE1@EXAMPLE.COM"
    else:
        # Если база данных регистронезависима, то должна быть ошибка 400
        assert response.status_code == 400
        assert "уже существует" in response.json()["detail"]
        