"""
FastAPI dependencies for authentication and authorization.
"""

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.user import User
from app.settings import settings
from app.utils.telegram_auth import TelegramAuthError, verify_telegram_webapp_init_data


async def get_current_user_from_webapp(
    x_tg_init_data: str | None = Header(None, alias="X-TG-INIT-DATA"),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Dependency that validates Telegram WebApp initData from the X-TG-INIT-DATA header
    and returns the authenticated User.

    Raises:
        HTTPException: 401 if initData is missing, invalid, or expired.
        HTTPException: 503 if BOT_TOKEN is not configured.
    """
    if not x_tg_init_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-TG-INIT-DATA header",
        )

    if not settings.BOT_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured on the server",
        )

    try:
        parsed = verify_telegram_webapp_init_data(
            init_data=x_tg_init_data,
            bot_token=settings.BOT_TOKEN,
        )
    except TelegramAuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication data: {exc}",
        ) from exc

    user_payload: dict = parsed.get("user") or {}
    telegram_id: int | None = user_payload.get("id")

    if not telegram_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="'user.id' not found in initData",
        )

    result = await db.execute(
        select(User)
        .where(User.telegram_id == telegram_id)
        .options(selectinload(User.settings))
    )
    user = result.scalar_one_or_none()

    if user is None:
        user = User(telegram_id=telegram_id)
        db.add(user)
        await db.flush()
        await db.refresh(user)

    return user
