from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from bot.settings import settings


def main_reply_keyboard() -> ReplyKeyboardMarkup:
    """
    Persistent reply-keyboard shown after /start.
    The single button opens the WebApp in Telegram's built-in browser.
    """
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="🍽 Открыть рецепты",
                    web_app=WebAppInfo(url=settings.WEBAPP_URL),
                )
            ]
        ],
        resize_keyboard=True,
        one_time_keyboard=False,
    )


def webapp_inline_keyboard() -> InlineKeyboardMarkup:
    """
    Inline variant — useful when you need the button inside a specific message.
    """
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🍽 Открыть рецепты",
                    web_app=WebAppInfo(url=settings.WEBAPP_URL),
                )
            ]
        ]
    )
