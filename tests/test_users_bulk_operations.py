import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_delete_nonexistent_user_multiple_times(client: AsyncClient):
    """Тест многократного удаления несуществующего пользователя"""
    fake_id = "12345678-1234-1234-1234-123456789012"

    # Пробуем удалить несколько раз
    for _ in range(3):
        response = await client.delete(f"/api/v1/users/{fake_id}")
        assert response.status_code == 404
        assert "не найден" in response.json()["detail"]


@pytest.mark.asyncio
async def test_delete_user_check_in_db(client: AsyncClient):
    """Тест удаления и проверки в БД"""
    # Создаем пользователя
    user_data = {
        "email": "checkdb@example.com",
        "name": "Check DB User",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]

    # Удаляем
    delete_response = await client.delete(f"/api/v1/users/{user_id}")
    assert delete_response.status_code == 204

    # Проверяем через GET
    get_response = await client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == 404

    # Проверяем через список
    list_response = await client.get("/api/v1/users/")
    users = list_response.json()
    assert not any(u["id"] == user_id for u in users)
    