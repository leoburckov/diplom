from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import secrets


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/userdata_db"

    # App
    APP_NAME: str = "UserData Service"
    DEBUG: bool = True
    SECRET_KEY: str = secrets.token_urlsafe(32)

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()
