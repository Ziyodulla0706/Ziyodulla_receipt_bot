from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/recipes_db"
    APP_TITLE: str = "Recipes API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    # Required for Telegram WebApp signature verification
    BOT_TOKEN: str = ""
    # Shared secret for bot-to-backend internal API authentication
    BOT_SECRET: str = ""

    # CORS origins for deployment, comma-separated list
    CORS_ORIGINS: str = "*"

    # Log level for deployment
    LOG_LEVEL: str = "INFO"


settings = Settings()
