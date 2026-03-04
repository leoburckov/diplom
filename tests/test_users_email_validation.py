import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_email_case_sensitivity(client: AsyncClient):
    """Тест регистрозависимости email в БД"""
    # Создаем пользователя с email в нижнем регистре
    user1_data = {
        "email": "casesensitive@example.com",
        "name": "Lower Case",
        "is_active": True
    }
    response1 = await client.post("/api/v1/users/", json=user1_data)
    assert response1.status_code == 201

    # Пытаемся создать с тем же email в верхнем регистре
    user2_data = {
        "email": "CASESENSITIVE@EXAMPLE.COM",
        "name": "Upper Case",
        "is_active": True
    }
    response2 = await client.post("/api/v1/users/", json=user2_data)

    # Проверяем поведение - в PostgreSQL строки регистрозависимы,
    # но домен example.com обычно нормализуется к нижнему регистру
    assert response2.status_code == 201

    # Получаем обоих пользователей
    get_response = await client.get("/api/v1/users/")
    users = get_response.json()
    emails = [u["email"] for u in users]

    assert "casesensitive@example.com" in emails
    # Email может быть нормализован к нижнему регистру для домена
    assert "CASESENSITIVE@example.com" in emails or "CASESENSITIVE@EXAMPLE.COM" in emails


@pytest.mark.asyncio
async def test_create_user_exact_duplicate(client: AsyncClient):
    """Тест создания точного дубликата email"""
    user_data = {
        "email": "exact@example.com",
        "name": "Original",
        "is_active": True
    }

    # Первый раз - успех
    response1 = await client.post("/api/v1/users/", json=user_data)
    assert response1.status_code == 201

    # Второй раз с тем же email - ошибка
    response2 = await client.post("/api/v1/users/", json=user_data)
    assert response2.status_code == 400
    assert "уже зарегистрирован" in response2.json()["detail"]


@pytest.mark.asyncio
async def test_email_with_plus_normalization(client: AsyncClient):
    """Тест email с плюсом (gmail style)"""
    user_data = {
        "email": "test+label@example.com",
        "name": "Plus Email",
        "is_active": True
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    assert response.json()["email"] == "test+label@example.com"
    