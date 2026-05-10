from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки локального клиента (те же переменные, что и у backend для PostgreSQL)."""

    DATABASE_URL: str
    POSTGRES_DB_SCHEMA: str = ""

    class Config:
        env_file = str(Path(__file__).resolve().parent.parent / ".env")
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()
