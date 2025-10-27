from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = Field(default="Organization Directory API", description="Название приложения")
    APP_VERSION: str = Field(default="1.0.0", description="Версия приложения")
    DEBUG: bool = Field(default=False, description="Режим отладки")

    DATABASE_URL: str = Field(description="URL базы данных PostgreSQL")
    DB_ECHO: bool = Field(default=False, description="Вывод SQL запросов")
    DB_POOL_SIZE: int = Field(default=5, ge=1, description="Размер пула соединений")
    DB_MAX_OVERFLOW: int = Field(
        default=10, ge=0, description="Максимальное количество дополнительных соединений"
    )

    API_KEY: str = Field(description="Ключ аутентификации API")

    CORS_ORIGINS: list[str] = Field(default=["*"], description="Разрешенные CORS источники")

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
