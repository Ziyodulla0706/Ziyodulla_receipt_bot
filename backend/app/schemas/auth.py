from pydantic import BaseModel, Field


class TelegramWebAppVerifyIn(BaseModel):
    """Request body for POST /auth/telegram-webapp/verify."""

    init_data: str = Field(
        ...,
        min_length=1,
        description="Raw URL-encoded initData string from Telegram.WebApp.initData",
    )


class TelegramWebAppVerifyOut(BaseModel):
    """Successful response from POST /auth/telegram-webapp/verify."""

    ok: bool = True
    telegram_id: int
    user_id: int
