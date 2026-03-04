import pytest
from httpx import AsyncClient
from uuid import UUID


@pytest.mark.asyncio
async def test_create_user(client: AsyncClient):
    """Тест создания пользователя"""
    user_data = {
        "email": "test@example.com",
        "name": "Test User",
        "is_active": True
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201

    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["name"] == user_data["name"]
    assert data["is_active"] == user_data["is_active"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data

    # Проверяем, что ID это валидный UUID
    UUID(data["id"])


@pytest.mark.asyncio
async def test_create_user_duplicate_email(client: AsyncClient):
    """Тест создания пользователя с существующим email"""
    user_data = {
        "email": "duplicate@example.com",
        "name": "First User",
        "is_active": True
    }

    # Создаем первого пользователя
    response1 = await client.post("/api/v1/users/", json=user_data)
    assert response1.status_code == 201

    # Пытаемся создать второго с тем же email
    response2 = await client.post("/api/v1/users/", json=user_data)
    assert response2.status_code == 400
    assert "уже зарегистрирован" in response2.json()["detail"]


@pytest.mark.asyncio
async def test_create_user_invalid_email(client: AsyncClient):
    """Тест создания пользователя с невалидным email"""
    user_data = {
        "email": "invalid-email",
        "name": "Test User",
        "is_active": True
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_user_empty_name(client: AsyncClient):
    """Тест создания пользователя с пустым именем"""
    user_data = {
        "email": "test@example.com",
        "name": "",
        "is_active": True
    }

    response = await client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_users(client: AsyncClient):
    """Тест получения списка пользователей"""
    # Создаем несколько пользователей
    users = [
        {"email": "user1@example.com", "name": "User 1", "is_active": True},
        {"email": "user2@example.com", "name": "User 2", "is_active": True},
    ]

    for user in users:
        response = await client.post("/api/v1/users/", json=user)
        assert response.status_code == 201

    # Получаем список
    response = await client.get("/api/v1/users/?skip=0&limit=10")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 2


@pytest.mark.asyncio
async def test_get_users_pagination(client: AsyncClient):
    """Тест пагинации"""
    # Создаем 5 пользователей
    for i in range(5):
        user_data = {
            "email": f"pagination{i}@example.com",
            "name": f"User {i}",
            "is_active": True
        }
        await client.post("/api/v1/users/", json=user_data)

    # Тестируем пагинацию
    response = await client.get("/api/v1/users/?skip=0&limit=3")
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.asyncio
async def test_get_user_by_id(client: AsyncClient):
    """Тест получения пользователя по ID"""
    # Создаем пользователя
    user_data = {
        "email": "getbyid@example.com",
        "name": "Get By ID",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    # Получаем по ID
    response = await client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == user_id
    assert data["email"] == user_data["email"]
    assert data["name"] == user_data["name"]


@pytest.mark.asyncio
async def test_get_user_not_found(client: AsyncClient):
    """Тест получения несуществующего пользователя"""
    fake_id = "12345678-1234-1234-1234-123456789012"
    response = await client.get(f"/api/v1/users/{fake_id}")
    assert response.status_code == 404
    assert "не найден" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_user_invalid_uuid(client: AsyncClient):
    """Тест получения пользователя с невалидным UUID"""
    response = await client.get("/api/v1/users/invalid-uuid")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_user(client: AsyncClient):
    """Тест обновления пользователя"""
    # Создаем пользователя
    user_data = {
        "email": "update@example.com",
        "name": "Before Update",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    # Обновляем данные
    update_data = {
        "name": "After Update",
        "is_active": False
    }
    response = await client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == user_id
    assert data["name"] == update_data["name"]
    assert data["is_active"] == update_data["is_active"]
    assert data["email"] == user_data["email"]


@pytest.mark.asyncio
async def test_update_user_partial(client: AsyncClient):
    """Тест частичного обновления"""
    # Создаем пользователя
    user_data = {
        "email": "partial@example.com",
        "name": "Partial User",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    # Обновляем только имя
    update_data = {"name": "New Name"}
    response = await client.put(f"/api/v1/users/{user_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["name"] == "New Name"
    assert data["email"] == user_data["email"]
    assert data["is_active"] == user_data["is_active"]


@pytest.mark.asyncio
async def test_update_user_not_found(client: AsyncClient):
    """Тест обновления несуществующего пользователя"""
    fake_id = "12345678-1234-1234-1234-123456789012"
    update_data = {"name": "New Name"}
    response = await client.put(f"/api/v1/users/{fake_id}", json=update_data)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_user_duplicate_email(client: AsyncClient):
    """Тест обновления с существующим email"""
    # Создаем первого пользователя
    user1_data = {
        "email": "user1@example.com",
        "name": "User 1",
        "is_active": True
    }
    await client.post("/api/v1/users/", json=user1_data)

    # Создаем второго пользователя
    user2_data = {
        "email": "user2@example.com",
        "name": "User 2",
        "is_active": True
    }
    response2 = await client.post("/api/v1/users/", json=user2_data)
    user2_id = response2.json()["id"]

    # Пытаемся обновить второго пользователя с email первого
    update_data = {"email": "user1@example.com"}
    response = await client.put(f"/api/v1/users/{user2_id}", json=update_data)
    assert response.status_code == 400
    assert "уже существует" in response.json()["detail"]


@pytest.mark.asyncio
async def test_delete_user(client: AsyncClient):
    """Тест удаления пользователя"""
    # Создаем пользователя
    user_data = {
        "email": "delete@example.com",
        "name": "To Be Deleted",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    # Удаляем
    response = await client.delete(f"/api/v1/users/{user_id}")
    assert response.status_code == 204

    # Проверяем, что пользователь действительно удален
    get_response = await client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_user_not_found(client: AsyncClient):
    """Тест удаления несуществующего пользователя"""
    fake_id = "12345678-1234-1234-1234-123456789012"
    response = await client.delete(f"/api/v1/users/{fake_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Тест проверки здоровья"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app"] == "UserData Service"


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """Тест корневого эндпоинта"""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "documentation" in data
    assert "endpoints" in data


@pytest.mark.asyncio
async def test_docs_endpoint(client: AsyncClient):
    """Тест доступности документации"""
    response = await client.get("/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
