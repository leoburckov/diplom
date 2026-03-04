from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.api.users import router as users_router
from app.core.database import engine, Base
from app.core.config import settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения
    """
    # Startup
    logger.info("🚀 Запуск приложения...")
    async with engine.begin() as conn:
        # Создаем таблицы, если их нет
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ База данных инициализирована")

    yield

    # Shutdown
    logger.info("🛑 Остановка приложения...")
    await engine.dispose()
    logger.info("✅ Соединения с БД закрыты")


# Создаем приложение FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    **UserData Service** - это асинхронный сервис для управления данными пользователей.

    ## Возможности:
    * Создание пользователей
    * Получение списка пользователей
    * Получение информации о конкретном пользователе
    * Обновление данных пользователя
    * Удаление пользователя

    ## Технологии:
    * FastAPI (асинхронный фреймворк)
    * SQLAlchemy (ORM)
    * PostgreSQL (база данных)
    * Pydantic (валидация данных)
    * OpenAPI (документация)
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    contact={
        "name": "Разработчик",
        "email": "developer@example.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(users_router)


@app.get("/")
async def root():
    """
    Корневой эндпоинт
    """
    return {
        "message": f"👋 Добро пожаловать в {settings.APP_NAME}!",
        "version": "1.0.0",
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json"
        },
        "endpoints": {
            "users": "/api/v1/users"
        }
    }


@app.get("/health")
async def health_check():
    """
    Проверка здоровья сервиса
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "debug": settings.DEBUG
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )


