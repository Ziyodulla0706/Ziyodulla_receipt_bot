"""
Entry point for the Recipes Telegram bot.

Run from the backend/ directory:
    python -m bot.main
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from bot.client import ensure_user, update_daily_recipe_setting
from bot.keyboards import main_reply_keyboard
from bot.settings import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    user = message.from_user
    telegram_id: int = user.id  # type: ignore[union-attr]
    first_name: str = user.first_name or "Гость"  # type: ignore[union-attr]

    logger.info(
        "New /start from telegram_id=%s username=%s first_name=%s",
        telegram_id,
        getattr(user, "username", None),
        first_name,
    )

    backend_user = await ensure_user(telegram_id)

    if backend_user is None:
        service_note = (
            "\n\n⚠️ <i>Сервис временно недоступен, некоторые функции могут не работать. "
            "Попробуйте позже.</i>"
        )
    else:
        service_note = ""

    greeting = (
        f"Привет, <b>{first_name}</b>! 👋\n\n"
        "Здесь ты найдёшь вкусные рецепты на русском и узбекском языках. "
        "Нажми кнопку ниже, чтобы открыть каталог."
        f"{service_note}"
    )

    await message.answer(
        text=greeting,
        parse_mode=ParseMode.HTML,
        reply_markup=main_reply_keyboard(),
    )


@router.message(Command("daily_on"))
async def cmd_daily_on(message: Message) -> None:
    """Enable daily recipe notifications."""
    user = message.from_user
    telegram_id: int = user.id  # type: ignore[union-attr]
    
    logger.info("Daily recipe ON requested by telegram_id=%s", telegram_id)
    
    success = await update_daily_recipe_setting(telegram_id, enabled=True)
    
    if success:
        await message.answer(
            "✅ Ежедневные уведомления включены!\n\n"
            "Каждый день вы будете получать новый рецепт. "
            "Чтобы отключить, используйте /daily_off"
        )
    else:
        await message.answer(
            "⚠️ Не удалось включить уведомления. Попробуйте позже."
        )


@router.message(Command("daily_off"))
async def cmd_daily_off(message: Message) -> None:
    """Disable daily recipe notifications."""
    user = message.from_user
    telegram_id: int = user.id  # type: ignore[union-attr]
    
    logger.info("Daily recipe OFF requested by telegram_id=%s", telegram_id)
    
    success = await update_daily_recipe_setting(telegram_id, enabled=False)
    
    if success:
        await message.answer(
            "🔕 Ежедневные уведомления отключены.\n\n"
            "Чтобы снова включить, используйте /daily_on"
        )
    else:
        await message.answer(
            "⚠️ Не удалось отключить уведомления. Попробуйте позже."
        )


async def main() -> None:
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(router)

    logger.info("Bot is starting (long-polling)...")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
