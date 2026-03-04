import pytest
from sqlalchemy import select, text
from app.core.database import engine, get_db
from tests.conftest import test_engine


@pytest.mark.asyncio
async def test_database_connection():
    """Тест подключения к базе данных"""
    async with test_engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        assert result.scalar() == 1


@pytest.mark.asyncio
async def test_get_db_dependency():
    """Тест зависимости get_db"""
    async for db in get_db():
        assert db is not None
        # Проверяем, что можно выполнить запрос
        result = await db.execute(text("SELECT 1"))
        assert result.scalar() == 1
        break


@pytest.mark.asyncio
async def test_engine_creation():
    """Тест создания движка"""
    assert engine is not None
    assert test_engine is not None
