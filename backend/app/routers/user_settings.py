"""
User settings router for managing daily recipe notifications and preferences.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_from_webapp
from app.models.user import User
from app.models.user_settings import UserSettings
from app.schemas.user_settings import UserSettingsIn, UserSettingsOut

router = APIRouter(prefix="/me", tags=["User Settings"])


@router.post("/settings", response_model=UserSettingsOut)
async def update_user_settings(
    payload: UserSettingsIn,
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> UserSettingsOut:
    """
    Update user settings (daily recipe notifications, language preference).
    """
    # Get or create user settings
    if current_user.settings:
        settings = current_user.settings
    else:
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)
    
    # Update fields
    settings.daily_recipe_enabled = payload.daily_recipe_enabled
    if payload.lang:
        settings.lang = payload.lang
    
    await db.commit()
    await db.refresh(settings)
    
    return settings


@router.get("/settings", response_model=UserSettingsOut)
async def get_user_settings(
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> UserSettingsOut:
    """
    Get current user settings.
    """
    # Get or create default settings
    if current_user.settings:
        return current_user.settings
    else:
        # Return default settings without persisting
        return UserSettingsOut(lang="ru", daily_recipe_enabled=False)
