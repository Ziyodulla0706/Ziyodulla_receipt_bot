"""
Daily recipe notification job.

Sends daily recipe to all users who have enabled daily_recipe_enabled.

Usage from backend/ directory:
    python -m app.jobs.send_daily_recipe --date 2026-03-04
    python -m app.jobs.send_daily_recipe  # uses today's date
"""

import argparse
import asyncio
import logging
import os
import sys
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import AsyncSessionLocal
from app.models.user import User
from app.models.user_settings import UserSettings
from app.routers.daily_recipe import get_daily_recipe_id
from app.models.recipe import Recipe, RecipeI18n
from app.settings import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def get_recipe_for_date(target_date: date, lang: str, db: AsyncSession):
    """Get the recipe for a specific date and language."""
    from sqlalchemy import func
    
    # Get total number of recipes
    count_stmt = select(func.count(Recipe.id))
    result = await db.execute(count_stmt)
    total_recipes = result.scalar() or 0
    
    if total_recipes == 0:
        logger.warning("No recipes available in database")
        return None, None
    
    # Deterministically select a recipe
    recipe_offset = get_daily_recipe_id(target_date, total_recipes) - 1
    
    # Get the recipe
    recipe_stmt = select(Recipe).offset(recipe_offset).limit(1)
    recipe_result = await db.execute(recipe_stmt)
    recipe = recipe_result.scalar_one_or_none()
    
    if not recipe:
        recipe_stmt = select(Recipe).limit(1)
        recipe_result = await db.execute(recipe_stmt)
        recipe = recipe_result.scalar_one_or_none()
        
        if not recipe:
            logger.warning("No recipes found despite count > 0")
            return None, None
    
    # Get translation
    i18n_stmt = select(RecipeI18n).where(
        RecipeI18n.recipe_id == recipe.id,
        RecipeI18n.lang == lang
    )
    i18n_result = await db.execute(i18n_stmt)
    i18n = i18n_result.scalar_one_or_none()
    
    if not i18n:
        i18n_stmt = select(RecipeI18n).where(
            RecipeI18n.recipe_id == recipe.id,
            RecipeI18n.lang == "ru"
        )
        i18n_result = await db.execute(i18n_stmt)
        i18n = i18n_result.scalar_one_or_none()
        
        if not i18n:
            logger.warning("No translation found for recipe_id=%s", recipe.id)
            return None, None
    
    return recipe, i18n


async def send_telegram_message(
    bot_token: str,
    chat_id: int,
    text: str,
    reply_markup: dict | None = None
) -> bool:
    """Send a message via Telegram Bot API."""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
    }
    
    if reply_markup:
        payload["reply_markup"] = reply_markup
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return True
    except Exception as e:
        logger.error("Failed to send message to chat_id=%s: %s", chat_id, e)
        return False


async def send_daily_recipes(target_date: date):
    """
    Main job function: send daily recipe to all subscribed users.
    """
    logger.info("Starting daily recipe job for date: %s", target_date)
    
    if not settings.BOT_TOKEN:
        logger.error("BOT_TOKEN not set in environment")
        return
    
    webapp_url = os.environ.get("WEBAPP_URL", "https://your-webapp.vercel.app")
    
    async with AsyncSessionLocal() as db:
        # Get all users with daily_recipe_enabled=True
        stmt = (
            select(User, UserSettings)
            .join(UserSettings, User.id == UserSettings.user_id)
            .where(UserSettings.daily_recipe_enabled == True)
        )
        
        result = await db.execute(stmt)
        users_settings = result.all()
        
        if not users_settings:
            logger.info("No users subscribed to daily recipe")
            return
        
        logger.info("Found %d subscribed users", len(users_settings))
        
        # Check if we have any recipes to send
        count_stmt = select(func.count(Recipe.id))
        count_result = await db.execute(count_stmt)
        recipe_count = count_result.scalar() or 0
        
        if recipe_count == 0:
            logger.warning("No recipes in database, skipping daily recipe job")
            return
        
        success_count = 0
        error_count = 0
        
        for user, user_settings in users_settings:
            lang = user_settings.lang
            
            # Get recipe for user's language
            recipe, i18n = await get_recipe_for_date(target_date, lang, db)
            
            if not recipe or not i18n:
                logger.warning("Could not get recipe for telegram_id=%s, skipping", user.telegram_id)
                error_count += 1
                continue
            
            # Prepare message
            prep_total = recipe.prep_time_min + recipe.cook_time_min
            difficulty_emoji = "⭐" * recipe.difficulty
            
            message_text = (
                f"🍽 <b>Рецепт дня</b>\n\n"
                f"<b>{i18n.title}</b>\n\n"
                f"{i18n.description or ''}\n\n"
                f"⏱ {prep_total} мин | {difficulty_emoji}\n\n"
                f"Откройте рецепт в приложении:"
            )
            
            # Create inline keyboard with deep link
            deep_link = f"{webapp_url}?startapp=recipe_{recipe.id}"
            inline_keyboard = {
                "inline_keyboard": [
                    [
                        {
                            "text": "Открыть рецепт 📖",
                            "url": deep_link
                        }
                    ]
                ]
            }
            
            # Send message
            success = await send_telegram_message(
                bot_token=settings.BOT_TOKEN,
                chat_id=user.telegram_id,
                text=message_text,
                reply_markup=inline_keyboard
            )
            
            if success:
                success_count += 1
                logger.info("Sent to telegram_id=%s (lang=%s, recipe_id=%s)", user.telegram_id, lang, recipe.id)
            else:
                error_count += 1
        
        logger.info(
            "Daily recipe job completed. Success: %d, Errors: %d",
            success_count,
            error_count
        )


def main():
    parser = argparse.ArgumentParser(description="Send daily recipe notifications")
    parser.add_argument(
        "--date",
        help="Target date in YYYY-MM-DD format (default: today)",
        default=None
    )
    args = parser.parse_args()
    
    if args.date:
        target_date = datetime.strptime(args.date, "%Y-%m-%d").date()
    else:
        target_date = date.today()
    
    asyncio.run(send_daily_recipes(target_date))


if __name__ == "__main__":
    main()
