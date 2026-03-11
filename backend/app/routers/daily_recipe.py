"""
Daily recipe router - provides the recipe of the day.
"""

import hashlib
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models.recipe import Recipe, RecipeI18n
from app.schemas.daily_recipe import DailyRecipeOut

router = APIRouter(prefix="/daily-recipe", tags=["Daily Recipe"])


def get_daily_recipe_id(target_date: date, total_recipes: int) -> int:
    """
    Deterministic function to select a recipe ID based on the date.
    Same date always returns the same recipe.
    """
    date_str = target_date.isoformat()
    hash_digest = hashlib.sha256(date_str.encode()).hexdigest()
    hash_int = int(hash_digest[:8], 16)
    return (hash_int % total_recipes) + 1


@router.get("/today", response_model=DailyRecipeOut)
async def get_today_recipe(
    lang: str = Query("ru", pattern="^(ru|uz)$"),
    db: AsyncSession = Depends(get_db),
) -> DailyRecipeOut:
    """
    Get the recipe of the day.
    The recipe is deterministically selected based on the current date.
    """
    today = date.today()
    
    # Get total number of recipes
    count_stmt = select(func.count(Recipe.id))
    result = await db.execute(count_stmt)
    total_recipes = result.scalar() or 0
    
    if total_recipes == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No recipes available",
        )
    
    # Deterministically select a recipe index
    recipe_offset = get_daily_recipe_id(today, total_recipes) - 1
    
    # Get the recipe
    recipe_stmt = select(Recipe).offset(recipe_offset).limit(1)
    recipe_result = await db.execute(recipe_stmt)
    recipe = recipe_result.scalar_one_or_none()
    
    if not recipe:
        # Fallback to first recipe if something goes wrong
        recipe_stmt = select(Recipe).limit(1)
        recipe_result = await db.execute(recipe_stmt)
        recipe = recipe_result.scalar_one_or_none()
        
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No recipes available",
            )
    
    # Get translation
    i18n_stmt = select(RecipeI18n).where(
        RecipeI18n.recipe_id == recipe.id,
        RecipeI18n.lang == lang
    )
    i18n_result = await db.execute(i18n_stmt)
    i18n = i18n_result.scalar_one_or_none()
    
    if not i18n:
        # Fallback to Russian if translation not found
        i18n_stmt = select(RecipeI18n).where(
            RecipeI18n.recipe_id == recipe.id,
            RecipeI18n.lang == "ru"
        )
        i18n_result = await db.execute(i18n_stmt)
        i18n = i18n_result.scalar_one_or_none()
        
        if not i18n:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipe translation not found",
            )
    
    return DailyRecipeOut(
        id=recipe.id,
        title=i18n.title,
        description=i18n.description,
        image_url=recipe.image_url,
        prep_time_min=recipe.prep_time_min,
        cook_time_min=recipe.cook_time_min,
        difficulty=recipe.difficulty,
    )
