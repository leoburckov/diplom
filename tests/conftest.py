import os
import sys
import pytest
import pytest_asyncio
import asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import sessionmaker

# Добавляем путь к корневой папке проекта
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings

# Тестовая база данных
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:0000@localhost:5432/userdata_test"

# Создаем тестовый движок
test_engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)


async def override_get_db():
    """Переопределение зависимости get_db для тестов"""
    async with TestSessionLocal() as session:
        yield session


# Подменяем зависимость get_db на тестовую
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Создание таблиц перед каждым тестом"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """HTTP клиент для тестирования API"""
    # Используем ASGITransport для тестирования без реального сервера
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture(scope="function")
def event_loop():
    """Создание event loop для тестов"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()


# Экспортируем test_engine для использования в тестах моделей
__all__ = ["test_engine", "client", "setup_database", "event_loop"]
