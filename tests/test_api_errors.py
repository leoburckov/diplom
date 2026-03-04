import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_invalid_endpoint(client: AsyncClient):
    """Тест несуществующего эндпоинта"""
    response = await client.get("/invalid-endpoint")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_method_not_allowed(client: AsyncClient):
    """Тест неподдерживаемого метода"""
    response = await client.put("/health")
    assert response.status_code == 405
