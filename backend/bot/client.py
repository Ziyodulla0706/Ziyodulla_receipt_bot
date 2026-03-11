"""
Thin async HTTP client that communicates with the Recipes backend API.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import httpx

from bot.settings import settings

logger = logging.getLogger(__name__)

_TIMEOUT = httpx.Timeout(10.0, connect=5.0)


@dataclass
class UserInfo:
    id: int
    telegram_id: int
    is_new: bool


async def ensure_user(telegram_id: int) -> UserInfo | None:
    """
    POST /users/ensure  →  create or fetch a user by telegram_id.

    Returns a UserInfo dataclass on success, or None if the backend
    is unreachable / returns an unexpected error.
    """
    url = f"{settings.BACKEND_URL.rstrip('/')}/users/ensure"
    payload = {"telegram_id": telegram_id}

    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return UserInfo(
                id=data["id"],
                telegram_id=data["telegram_id"],
                is_new=data.get("is_new", False),
            )
    except httpx.ConnectError:
        logger.warning("Backend unreachable at %s", url)
    except httpx.TimeoutException:
        logger.warning("Backend timed out at %s", url)
    except httpx.HTTPStatusError as exc:
        logger.error("Backend returned %s for %s", exc.response.status_code, url)
    except Exception:
        logger.exception("Unexpected error calling backend at %s", url)

    return None


async def update_daily_recipe_setting(telegram_id: int, enabled: bool, lang: str = "ru") -> bool:
    """
    Update daily recipe notification setting for a user via internal bot API.
    
    Returns True on success, False on failure.
    """
    url = f"{settings.BACKEND_URL.rstrip('/')}/internal/users/{telegram_id}/settings"
    payload = {
        "daily_recipe_enabled": enabled,
        "lang": lang,
    }
    
    if not settings.BOT_SECRET:
        logger.error("BOT_SECRET not configured, cannot call internal API")
        return False
    
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            response = await client.post(
                url,
                json=payload,
                headers={"X-BOT-SECRET": settings.BOT_SECRET}
            )
            response.raise_for_status()
            logger.info("Successfully updated daily_recipe_enabled=%s for telegram_id=%s", enabled, telegram_id)
            return True
    except httpx.HTTPStatusError as exc:
        logger.error("Backend returned %s for internal settings update: %s", exc.response.status_code, exc)
        return False
    except Exception as exc:
        logger.error("Failed to update daily recipe setting: %s", exc)
        return False
