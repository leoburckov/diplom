import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_main_app_title(client: AsyncClient):
    """Тест заголовка приложения"""
    response = await client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data["info"]["title"] == "UserData Service"


@pytest.mark.asyncio
async def test_main_app_version(client: AsyncClient):
    """Тест версии приложения"""
    response = await client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert data["info"]["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_cors_headers(client: AsyncClient):
    """Тест CORS заголовков"""
    response = await client.options(
        "/api/v1/users/",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        }
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers


@pytest.mark.asyncio
async def test_health_check_debug_mode(client: AsyncClient):
    """Тест health check в debug режиме"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["debug"] is True  # В тестах DEBUG=True
