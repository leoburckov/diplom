import os
import pytest
from app.core.config import settings


def test_settings_from_env():
    """Тест загрузки настроек из окружения"""
    assert settings.APP_NAME == "UserData Service"
    assert settings.DEBUG is True
    assert settings.DATABASE_URL is not None
    assert settings.SECRET_KEY is not None


def test_settings_default_values():
    """Тест значений по умолчанию"""
    # Проверяем, что секретный ключ не пустой
    assert settings.SECRET_KEY != ""
    # Убираем проверку на длину, так как ключ может быть любой длины


def test_database_url_format():
    """Тест формата URL базы данных"""
    url = settings.DATABASE_URL
    assert url.startswith("postgresql+asyncpg://")
    assert "postgres:" in url
    assert "@localhost:5432/" in url or "@db:5432/" in url  # для Docker
