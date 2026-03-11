"""
Unit-tests for app.utils.telegram_auth.verify_telegram_webapp_init_data.

Run from the backend/ directory:
    pytest tests/test_telegram_auth.py -v

No database, no network, no bot token needed — all signatures are
computed in-test using the same HMAC algorithm.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

import pytest

from app.utils.telegram_auth import (
    TelegramAuthError,
    TelegramAuthExpiredError,
    verify_telegram_webapp_init_data,
)

# ──────────────────────────────────────────────
# Helpers to build valid test payloads
# ──────────────────────────────────────────────

TEST_BOT_TOKEN = "123456789:AAtest_fake_token_for_unit_tests_only"

_FAKE_USER = {
    "id": 9_999_999,
    "first_name": "Test",
    "last_name": "User",
    "username": "testuser",
    "language_code": "ru",
}


def _sign(params: dict[str, str], bot_token: str) -> str:
    """Return HMAC-SHA256 hex digest for the given params dict."""
    data_check_string = "\n".join(
        f"{k}={v}" for k, v in sorted(params.items()) if k != "hash"
    )
    secret_key = hmac.new(
        key=b"WebAppData", msg=bot_token.encode(), digestmod=hashlib.sha256
    ).digest()
    return hmac.new(
        key=secret_key, msg=data_check_string.encode(), digestmod=hashlib.sha256
    ).hexdigest()


def _build_init_data(
    *,
    bot_token: str = TEST_BOT_TOKEN,
    auth_date: int | None = None,
    user: dict | None = None,
    tamper_hash: bool = False,
    extra_params: dict[str, str] | None = None,
) -> str:
    """Build a correctly-signed initData string (or a tampered one)."""
    if auth_date is None:
        auth_date = int(time.time())
    if user is None:
        user = _FAKE_USER

    params: dict[str, str] = {
        "auth_date": str(auth_date),
        "user": json.dumps(user, separators=(",", ":")),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
    }
    if extra_params:
        params.update(extra_params)

    params["hash"] = _sign(params, bot_token)

    if tamper_hash:
        params["hash"] = "0" * 64

    return urlencode(params)


# ──────────────────────────────────────────────
# Tests
# ──────────────────────────────────────────────


class TestVerifySuccess:
    def test_returns_parsed_dict_with_user(self) -> None:
        init_data = _build_init_data()
        result = verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)
        assert isinstance(result, dict)
        assert result["user"]["id"] == _FAKE_USER["id"]
        assert result["user"]["username"] == "testuser"

    def test_returns_auth_date(self) -> None:
        now = int(time.time())
        init_data = _build_init_data(auth_date=now)
        result = verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)
        assert result["auth_date"] == str(now)

    def test_skips_expiry_check_when_max_age_zero(self) -> None:
        old_date = int(time.time()) - 999_999
        init_data = _build_init_data(auth_date=old_date)
        # Should NOT raise even though auth_date is ancient
        result = verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN, max_age_seconds=0)
        assert result["user"]["id"] == _FAKE_USER["id"]

    def test_extra_params_included_in_result(self) -> None:
        init_data = _build_init_data(extra_params={"chat_type": "private"})
        result = verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)
        assert result["chat_type"] == "private"


class TestVerifyFailure:
    def test_raises_on_tampered_hash(self) -> None:
        init_data = _build_init_data(tamper_hash=True)
        with pytest.raises(TelegramAuthError, match="Signature mismatch"):
            verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)

    def test_raises_on_wrong_bot_token(self) -> None:
        init_data = _build_init_data()
        with pytest.raises(TelegramAuthError, match="Signature mismatch"):
            verify_telegram_webapp_init_data(init_data, "999:wrong_token")

    def test_raises_on_missing_hash(self) -> None:
        params = {
            "auth_date": str(int(time.time())),
            "user": json.dumps(_FAKE_USER),
        }
        init_data = urlencode(params)
        with pytest.raises(TelegramAuthError, match="Missing 'hash'"):
            verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)

    def test_raises_on_empty_init_data(self) -> None:
        with pytest.raises(TelegramAuthError, match="init_data is empty"):
            verify_telegram_webapp_init_data("", TEST_BOT_TOKEN)

    def test_raises_on_empty_bot_token(self) -> None:
        init_data = _build_init_data()
        with pytest.raises(TelegramAuthError, match="bot_token is not configured"):
            verify_telegram_webapp_init_data(init_data, "")

    def test_raises_on_expired_auth_date(self) -> None:
        old_date = int(time.time()) - 90_000  # 25 hours ago
        init_data = _build_init_data(auth_date=old_date)
        with pytest.raises(TelegramAuthExpiredError, match="expired"):
            verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN, max_age_seconds=86_400)

    def test_raises_on_missing_auth_date(self) -> None:
        params: dict[str, str] = {
            "user": json.dumps(_FAKE_USER, separators=(",", ":")),
            "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        }
        params["hash"] = _sign(params, TEST_BOT_TOKEN)
        init_data = urlencode(params)
        with pytest.raises(TelegramAuthError, match="auth_date"):
            verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)

    def test_raises_on_malformed_user_json(self) -> None:
        params: dict[str, str] = {
            "auth_date": str(int(time.time())),
            "user": "{not_valid_json",
        }
        params["hash"] = _sign(params, TEST_BOT_TOKEN)
        init_data = urlencode(params)
        with pytest.raises(TelegramAuthError, match="Cannot parse 'user' JSON"):
            verify_telegram_webapp_init_data(init_data, TEST_BOT_TOKEN)
