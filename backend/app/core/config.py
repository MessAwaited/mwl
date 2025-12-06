from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "MWL - Made With Love"
    DEBUG: bool = True

    # Пример: postgresql://user:password@localhost:5432/mwl_db
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/mwl_db"

    # Разрешённые источники для CORS (через запятую или массив в переменных окружения)
    BACKEND_CORS_ORIGINS: list[str] = ["*"]

    JWT_SECRET: str = "CHANGE_ME_TO_RANDOM_SECRET"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 день

    OCR_ENABLED: bool = False
    OCR_LANG: str = "rus+eng"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
