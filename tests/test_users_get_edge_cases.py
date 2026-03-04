import pytest
from httpx import AsyncClient
import uuid


@pytest.mark.asyncio
async def test_get_user_valid_uuid_not_found(client: AsyncClient):
    """Тест получения пользователя с валидным UUID но несуществующим"""
    valid_uuid = str(uuid.uuid4())
    response = await client.get(f"/api/v1/users/{valid_uuid}")
    assert response.status_code == 404
    assert "не найден" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_user_with_query_params(client: AsyncClient):
    """Тест получения пользователя с query параметрами (должны игнорироваться)"""
    # Создаем пользователя
    user_data = {
        "email": "queryparams@example.com",
        "name": "Query Params",
        "is_active": True
    }
    create_response = await client.post("/api/v1/users/", json=user_data)
    user_id = create_response.json()["id"]

    # Получаем с query параметрами
    response = await client.get(f"/api/v1/users/{user_id}?skip=10&limit=5")
    assert response.status_code == 200
    assert response.json()["id"] == user_id
