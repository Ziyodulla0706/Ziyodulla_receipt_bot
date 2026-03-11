"""
Internal endpoints for bot-to-backend communication.
Secured with BOT_SECRET header instead of Telegram WebApp initData.
"""

import logging

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.user_settings import UserSettings
from app.schemas.user_settings import UserSettingsOut
from app.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/internal", tags=["Internal"])


class UpdateSettingsRequest(BaseModel):
    daily_recipe_enabled: bool
    lang: str = "ru"


async def verify_bot_secret(
    x_bot_secret: str | None = Header(None, alias="X-BOT-SECRET"),
) -> None:
    """Verify that the request comes from the bot using shared secret."""
    if not settings.BOT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="BOT_SECRET is not configured on the server",
        )
    
    if not x_bot_secret or x_bot_secret != settings.BOT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-BOT-SECRET header",
        )


@router.post("/users/{telegram_id}/settings", response_model=UserSettingsOut)
async def update_user_settings_internal(
    telegram_id: int,
    payload: UpdateSettingsRequest,
    db: AsyncSession = Depends(get_db),
    _verified: None = Depends(verify_bot_secret),
) -> UserSettingsOut:
    """
    Update user settings for bot commands.
    Requires X-BOT-SECRET header for authentication.
    
    This endpoint ensures the user exists and updates/creates their settings.
    """
    if telegram_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid telegram_id",
        )
    
    lang = payload.lang if payload.lang in ("ru", "uz") else "ru"
    
    # Ensure user exists
    result = await db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        user = User(telegram_id=telegram_id)
        db.add(user)
        await db.flush()
        await db.refresh(user)
        logger.info("Created user with telegram_id=%s via internal endpoint", telegram_id)
    
    # Get or create settings
    result = await db.execute(
        select(UserSettings).where(UserSettings.user_id == user.id)
    )
    user_settings = result.scalar_one_or_none()
    
    if user_settings is None:
        user_settings = UserSettings(
            user_id=user.id,
            lang=lang,
            daily_recipe_enabled=payload.daily_recipe_enabled,
        )
        db.add(user_settings)
    else:
        user_settings.lang = lang
        user_settings.daily_recipe_enabled = payload.daily_recipe_enabled
    
    await db.flush()
    await db.refresh(user_settings)
    
    logger.info(
        "Updated settings for telegram_id=%s: daily_recipe_enabled=%s, lang=%s",
        telegram_id, payload.daily_recipe_enabled, lang
    )
    
    return user_settings
