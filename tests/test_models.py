import pytest
from sqlalchemy import select, insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.core.models import User
from tests.conftest import test_engine, TestSessionLocal


@pytest.mark.asyncio
async def test_user_model_create():
    """Тест создания модели User"""
    async with TestSessionLocal() as session:
        # Создаем пользователя
        user = User(
            email="model@example.com",
            name="Model User",
            is_active=True
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        assert user.id is not None
        assert user.email == "model@example.com"
        assert user.name == "Model User"
        assert user.is_active is True


@pytest.mark.asyncio
async def test_user_model_unique_email():
    """Тест уникальности email в модели"""
    async with TestSessionLocal() as session:
        # Создаем первого пользователя
        user1 = User(
            email="unique@example.com",
            name="First User"
        )
        session.add(user1)
        await session.commit()

        # Пытаемся создать второго с тем же email
        user2 = User(
            email="unique@example.com",
            name="Second User"
        )
        session.add(user2)

        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()


@pytest.mark.asyncio
async def test_user_model_default_active():
    """Тест значения is_active по умолчанию"""
    async with TestSessionLocal() as session:
        user = User(
            email="default@example.com",
            name="Default User"
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        assert user.is_active is True


@pytest.mark.asyncio
async def test_user_model_timestamps():
    """Тест автоматических временных меток"""
    async with TestSessionLocal() as session:
        user = User(
            email="timestamps@example.com",
            name="Timestamps User"
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        assert user.created_at is not None
        assert user.updated_at is not None


@pytest.mark.asyncio
async def test_user_model_str():
    """Тест строкового представления модели"""
    async with TestSessionLocal() as session:
        user = User(
            email="str@example.com",
            name="Str User"
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        assert str(user) == f"<User str@example.com>"
        assert repr(user) == f"<User str@example.com>"


@pytest.mark.asyncio
async def test_user_model_to_dict():
    """Тест метода to_dict"""
    async with TestSessionLocal() as session:
        user = User(
            email="todict@example.com",
            name="To Dict User"
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        user_dict = user.to_dict()
        assert user_dict["email"] == "todict@example.com"
        assert user_dict["name"] == "To Dict User"
        assert "id" in user_dict
        assert "created_at" in user_dict
        assert "updated_at" in user_dict
        assert "is_active" in user_dict
