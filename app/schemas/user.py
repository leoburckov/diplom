from pydantic import BaseModel, EmailStr, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional


# Базовая схема
class UserBase(BaseModel):
    """Базовая схема пользователя"""
    email: EmailStr = Field(..., description="Email пользователя")
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Имя пользователя"
    )
    is_active: bool = Field(True, description="Статус активности")


# Схема для создания пользователя
class UserCreate(UserBase):
    """Схема для создания нового пользователя"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "name": "Иван Петров",
                "is_active": True
            }
        }
    )


# Схема для обновления пользователя
class UserUpdate(BaseModel):
    """Схема для обновления данных пользователя"""
    email: Optional[EmailStr] = Field(None, description="Email пользователя")
    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="Имя пользователя"
    )
    is_active: Optional[bool] = Field(None, description="Статус активности")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Петр Иванов",
                "is_active": False
            }
        }
    )


# Схема для ответа (полная информация о пользователе)
class UserResponse(UserBase):
    """Схема для ответа с полными данными пользователя"""
    id: UUID = Field(..., description="Уникальный идентификатор")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "user@example.com",
                "name": "Иван Петров",
                "is_active": True,
                "created_at": "2024-01-01T12:00:00",
                "updated_at": "2024-01-01T12:00:00"
            }
        }
    )
