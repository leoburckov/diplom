import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_users_pagination_edge_values(client: AsyncClient):
    """Тест пагинации с граничными значениями"""
    # Создаем 5 пользователей
    for i in range(5):
        await client.post("/api/v1/users/", json={
            "email": f"edge{i}@example.com",
            "name": f"User {i}",
            "is_active": True
        })

    # skip = 0, limit = 500 (максимум)
    response = await client.get("/api/v1/users/?skip=0&limit=500")
    assert response.status_code == 200
    assert len(response.json()) >= 5

    # skip = 3, limit = 1
    response = await client.get("/api/v1/users/?skip=3&limit=1")
    assert response.status_code == 200
    assert len(response.json()) == 1

    # skip = 10, limit = 10 (за пределами)
    response = await client.get("/api/v1/users/?skip=10&limit=10")
    assert response.status_code == 200
    assert len(response.json()) == 0
    