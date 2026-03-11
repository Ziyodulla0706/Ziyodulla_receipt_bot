from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    BOT_TOKEN: str
    WEBAPP_URL: str
    BACKEND_URL: str = "http://localhost:8000"
    BOT_SECRET: str = ""


settings = BotSettings()
