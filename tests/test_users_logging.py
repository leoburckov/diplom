import pytest
import logging
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_delete_user_logging(client: AsyncClient, caplog):
    """Тест логирования при удалении пользователя"""
    caplog.set_level(logging.INFO)

    # Создаем пользователя
    user_data = {
        "email": "logdelete@example.com",
        "name": "Log Delete",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]

    # Удаляем
    response = await client.delete(f"/api/v1/users/{user_id}")
    assert response.status_code == 204

    # Проверяем логи
    assert f"Удаление пользователя с ID: {user_id}" in caplog.text


@pytest.mark.asyncio
async def test_create_user_logging(client: AsyncClient, caplog):
    """Тест логирования при создании пользователя"""
    caplog.set_level(logging.INFO)

    user_data = {
        "email": "createlog@example.com",
        "name": "Create Log",
        "is_active": True
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    user_id = response.json()["id"]

    assert f"Создание пользователя с email: createlog@example.com" in caplog.text
    assert f"Пользователь создан с ID: {user_id}" in caplog.text


@pytest.mark.asyncio
async def test_get_user_not_found_logging(client: AsyncClient, caplog):
    """Тест логирования при ненайденном пользователе"""
    caplog.set_level(logging.WARNING)

    fake_id = "12345678-1234-1234-1234-123456789012"
    response = await client.get(f"/api/v1/users/{fake_id}")
    assert response.status_code == 404

    assert f"Пользователь с ID {fake_id} не найден" in caplog.text
    