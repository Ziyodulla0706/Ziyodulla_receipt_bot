"""
Telegram WebApp initData signature verification.

Algorithm (official Telegram docs):
  1. Parse initData query string into a dict.
  2. Extract and remove the `hash` field.
  3. Sort remaining key=value pairs alphabetically by key,
     join with newline → data_check_string.
  4. secret_key  = HMAC-SHA256(key=b"WebAppData", msg=bot_token.encode())
  5. expected    = HMAC-SHA256(key=secret_key, msg=data_check_string.encode()).hexdigest()
  6. Compare expected == hash  (constant-time).

Reference: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any
from urllib.parse import parse_qsl, unquote


class TelegramAuthError(Exception):
    """Raised when initData fails validation."""


class TelegramAuthExpiredError(TelegramAuthError):
    """Raised when the auth_date is too old."""


def _build_data_check_string(params: dict[str, str]) -> str:
    """Return the sorted 'key=value\\n...' string excluding the hash field."""
    return "\n".join(
        f"{key}={value}"
        for key, value in sorted(params.items())
        if key != "hash"
    )


def _compute_secret_key(bot_token: str) -> bytes:
    return hmac.new(
        key=b"WebAppData",
        msg=bot_token.encode(),
        digestmod=hashlib.sha256,
    ).digest()


def _compute_hash(secret_key: bytes, data_check_string: str) -> str:
    return hmac.new(
        key=secret_key,
        msg=data_check_string.encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()


def verify_telegram_webapp_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86_400,
) -> dict[str, Any]:
    """
    Validate Telegram WebApp initData and return the parsed payload.

    Parameters
    ----------
    init_data:
        Raw URL-encoded string from ``Telegram.WebApp.initData``.
    bot_token:
        The bot token used to sign the data.
    max_age_seconds:
        How old (in seconds) the ``auth_date`` is allowed to be.
        Default is 24 hours.  Pass 0 to skip the check.

    Returns
    -------
    dict
        Parsed fields.  ``user`` key contains the parsed user dict.

    Raises
    ------
    TelegramAuthError
        If the hash is missing, invalid, or the data is malformed.
    TelegramAuthExpiredError
        If ``auth_date`` is older than ``max_age_seconds``.
    """
    if not init_data:
        raise TelegramAuthError("init_data is empty")

    if not bot_token:
        raise TelegramAuthError("bot_token is not configured")

    params: dict[str, str] = dict(parse_qsl(init_data, keep_blank_values=True))

    received_hash = params.get("hash")
    if not received_hash:
        raise TelegramAuthError("Missing 'hash' field in init_data")

    data_check_string = _build_data_check_string(params)
    secret_key = _compute_secret_key(bot_token)
    expected_hash = _compute_hash(secret_key, data_check_string)

    if not hmac.compare_digest(expected_hash, received_hash):
        raise TelegramAuthError("Signature mismatch: init_data is invalid or tampered")

    if max_age_seconds > 0:
        auth_date_raw = params.get("auth_date")
        if not auth_date_raw:
            raise TelegramAuthError("Missing 'auth_date' field in init_data")
        try:
            auth_date = int(auth_date_raw)
        except ValueError:
            raise TelegramAuthError("'auth_date' is not a valid integer")

        age = int(time.time()) - auth_date
        if age > max_age_seconds:
            raise TelegramAuthExpiredError(
                f"init_data expired: auth_date is {age}s old (max {max_age_seconds}s)"
            )

    result: dict[str, Any] = dict(params)

    user_raw = params.get("user")
    if user_raw:
        try:
            result["user"] = json.loads(unquote(user_raw))
        except json.JSONDecodeError as exc:
            raise TelegramAuthError(f"Cannot parse 'user' JSON: {exc}") from exc

    return result
