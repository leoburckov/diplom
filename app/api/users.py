from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from typing import List, Optional
from uuid import UUID
import logging

from app.core.database import get_db
from app.core.models import User as UserModel
from app.schemas.user import UserCreate, UserUpdate, UserResponse

# Настройка логирования
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать пользователя",
    description="Создает нового пользователя с указанными данными"
)
async def create_user(
        user_data: UserCreate,
        db: AsyncSession = Depends(get_db)
):
    """
    Создать нового пользователя:

    - **email**: email пользователя (должен быть уникальным)
    - **name**: имя пользователя
    - **is_active**: статус активности (по умолчанию true)
    """
    logger.info(f"Создание пользователя с email: {user_data.email}")

    # Проверяем, существует ли пользователь с таким email
    query = select(UserModel).where(UserModel.email == user_data.email)
    result = await db.execute(query)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        logger.warning(f"Пользователь с email {user_data.email} уже существует")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email уже зарегистрирован"
        )

    # Создаем нового пользователя
    db_user = UserModel(**user_data.model_dump())
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    logger.info(f"Пользователь создан с ID: {db_user.id}")
    return db_user


@router.get(
    "/",
    response_model=List[UserResponse],
    summary="Список пользователей",
    description="Возвращает список всех пользователей с пагинацией"
)
async def get_users(
        skip: int = Query(0, ge=0, description="Сколько записей пропустить"),
        limit: int = Query(100, ge=1, le=500, description="Сколько записей вернуть"),
        db: AsyncSession = Depends(get_db)
):
    """
    Получить список пользователей:

    - **skip**: количество пропускаемых записей
    - **limit**: максимальное количество записей в ответе
    """
    logger.info(f"Запрос списка пользователей: skip={skip}, limit={limit}")

    query = select(UserModel).offset(skip).limit(limit).order_by(UserModel.created_at)
    result = await db.execute(query)
    users = result.scalars().all()

    logger.info(f"Найдено пользователей: {len(users)}")
    return users


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Получить пользователя",
    description="Возвращает информацию о пользователе по его ID"
)
async def get_user(
        user_id: UUID,
        db: AsyncSession = Depends(get_db)
):
    """
    Получить пользователя по ID:

    - **user_id**: UUID пользователя
    """
    logger.info(f"Поиск пользователя с ID: {user_id}")

    query = select(UserModel).where(UserModel.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        logger.warning(f"Пользователь с ID {user_id} не найден")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Обновить пользователя",
    description="Обновляет данные существующего пользователя"
)
async def update_user(
        user_id: UUID,
        user_data: UserUpdate,
        db: AsyncSession = Depends(get_db)
):
    """
    Обновить данные пользователя:

    - **user_id**: UUID пользователя
    - **email**: новый email (опционально)
    - **name**: новое имя (опционально)
    - **is_active**: новый статус (опционально)
    """
    logger.info(f"Обновление пользователя с ID: {user_id}")

    # Проверяем существование пользователя
    query = select(UserModel).where(UserModel.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        logger.warning(f"Пользователь с ID {user_id} не найден")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    # Если обновляется email, проверяем уникальность
    if user_data.email and user_data.email != user.email:
        email_query = select(UserModel).where(UserModel.email == user_data.email)
        email_result = await db.execute(email_query)
        existing_user = email_result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует"
            )

    # Обновляем только переданные поля
    update_data = user_data.model_dump(exclude_unset=True)
    if update_data:
        stmt = (
            update(UserModel)
            .where(UserModel.id == user_id)
            .values(**update_data)
            .returning(UserModel)
        )
        result = await db.execute(stmt)
        await db.commit()
        updated_user = result.scalar_one()
        logger.info(f"Пользователь {user_id} обновлен")
        return updated_user

    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить пользователя",
    description="Удаляет пользователя по ID"
)
async def delete_user(
        user_id: UUID,
        db: AsyncSession = Depends(get_db)
):
    """
    Удалить пользователя:

    - **user_id**: UUID пользователя
    """
    logger.info(f"Удаление пользователя с ID: {user_id}")

    # Проверяем существование пользователя
    query = select(UserModel).where(UserModel.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        logger.warning(f"Пользователь с ID {user_id} не найден")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    # Удаляем пользователя
    stmt = delete(UserModel).where(UserModel.id == user_id)
    await db.execute(stmt)
    await db.commit()

    logger.info(f"Пользователь {user_id} удален")
    return None