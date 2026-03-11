import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.auth import TelegramWebAppVerifyIn, TelegramWebAppVerifyOut
from app.settings import settings
from app.utils.telegram_auth import (
    TelegramAuthError,
    TelegramAuthExpiredError,
    verify_telegram_webapp_init_data,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


async def _ensure_user(telegram_id: int, db: AsyncSession) -> User:
    """Return existing user or create a new one for the given telegram_id."""
    result = await db.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()

    if user is None:
        user = User(telegram_id=telegram_id)
        db.add(user)
        await db.flush()
        await db.refresh(user)
        logger.info("Created new user telegram_id=%s id=%s", telegram_id, user.id)
    else:
        logger.debug("Found existing user telegram_id=%s id=%s", telegram_id, user.id)

    return user


@router.post(
    "/telegram-webapp/verify",
    response_model=TelegramWebAppVerifyOut,
    summary="Verify Telegram WebApp initData and ensure user exists",
)
async def verify_telegram_webapp(
    payload: TelegramWebAppVerifyIn,
    db: AsyncSession = Depends(get_db),
) -> TelegramWebAppVerifyOut:
    """
    Verify the HMAC-SHA256 signature of Telegram WebApp ``initData``.

    - **401** if the signature is invalid.
    - **401** if ``auth_date`` is older than 24 hours.
    - **503** if ``BOT_TOKEN`` is not configured on the server.
    - **200** with ``ok=true``, ``telegram_id``, and ``user_id`` on success.
    """
    if not settings.BOT_TOKEN:
        logger.error("BOT_TOKEN is not set — cannot verify WebApp initData")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="WebApp authentication is not configured on the server.",
        )

    try:
        parsed = verify_telegram_webapp_init_data(
            init_data=payload.init_data,
            bot_token=settings.BOT_TOKEN,
        )
    except TelegramAuthExpiredError as exc:
        logger.warning("Expired initData: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication data has expired: {exc}",
        ) from exc
    except TelegramAuthError as exc:
        logger.warning("Invalid initData: %s", exc)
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

    db_user = await _ensure_user(telegram_id=telegram_id, db=db)

    return TelegramWebAppVerifyOut(
        ok=True,
        telegram_id=telegram_id,
        user_id=db_user.id,
    )
