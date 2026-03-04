import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_user_name_with_numbers(client: AsyncClient):
    """Тест создания пользователя с именем, содержащим цифры"""
    user_data = {
        "email": "numbers@example.com",
        "name": "User 123",
        "is_active": True
    }
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_user_name_with_special_chars(client: AsyncClient):
    """Тест создания пользователя с именем, содержащим спецсимволы"""
    user_data = {
        "email": "special@example.com",
        "name": "User!@#",
        "is_active": True
    }
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_user_email_with_plus(client: AsyncClient):
    """Тест создания пользователя с email, содержащим +"""
    user_data = {
        "email": "test+label@example.com",
        "name": "Plus Email User",
        "is_active": True
    }
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_user_email_with_dots(client: AsyncClient):
    """Тест создания пользователя с email, содержащим точки"""
    user_data = {
        "email": "first.last@example.com",
        "name": "Dot Email User",
        "is_active": True
    }
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_user_email_subdomain(client: AsyncClient):
    """Тест создания пользователя с email на поддомене"""
    user_data = {
        "email": "user@sub.example.com",
        "name": "Subdomain User",
        "is_active": True
    }
    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
