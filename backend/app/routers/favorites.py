import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import get_current_user_from_webapp
from app.models.favorite import Favorite
from app.models.recipe import Recipe, RecipeI18n
from app.models.user import User
from app.schemas.favorite import FavoriteRecipeListItem, FavoriteStatusOut, SimpleOkResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/favorites", tags=["favorites"])

Lang = Literal["ru", "uz"]


@router.get("", response_model=list[FavoriteRecipeListItem])
async def list_favorites(
    lang: Lang = Query(default="ru"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> list[FavoriteRecipeListItem]:
    """
    Get the current user's favorite recipes.
    Requires X-TG-INIT-DATA header.
    """
    stmt = (
        select(Recipe)
        .join(Favorite, Favorite.recipe_id == Recipe.id)
        .where(Favorite.user_id == current_user.id)
        .options(selectinload(Recipe.translations))
        .order_by(Favorite.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    result = await db.execute(stmt)
    recipes = result.scalars().all()

    output: list[FavoriteRecipeListItem] = []
    for recipe in recipes:
        translation = next((t for t in recipe.translations if t.lang == lang), None)
        if translation is None:
            continue
        output.append(
            FavoriteRecipeListItem(
                id=recipe.id,
                title=translation.title,
                image_url=recipe.image_url,
                total_time=recipe.prep_time_min + recipe.cook_time_min,
                difficulty=recipe.difficulty,
                servings_default=recipe.servings_default,
            )
        )

    return output


@router.post("/{recipe_id}", response_model=SimpleOkResponse, status_code=200)
async def add_to_favorites(
    recipe_id: int,
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> SimpleOkResponse:
    """
    Add a recipe to the current user's favorites.
    Idempotent: returns ok=true even if already favorited.
    Requires X-TG-INIT-DATA header.
    """
    recipe_exists = await db.execute(select(Recipe.id).where(Recipe.id == recipe_id))
    if not recipe_exists.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found",
        )

    existing = await db.execute(
        select(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.recipe_id == recipe_id,
        )
    )
    if existing.scalar_one_or_none() is not None:
        return SimpleOkResponse(ok=True)

    favorite = Favorite(user_id=current_user.id, recipe_id=recipe_id)
    db.add(favorite)
    await db.flush()
    logger.info("User %s added recipe %s to favorites", current_user.id, recipe_id)

    return SimpleOkResponse(ok=True)


@router.delete("/{recipe_id}", response_model=SimpleOkResponse, status_code=200)
async def remove_from_favorites(
    recipe_id: int,
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> SimpleOkResponse:
    """
    Remove a recipe from the current user's favorites.
    Idempotent: returns ok=true even if not favorited.
    Requires X-TG-INIT-DATA header.
    """
    result = await db.execute(
        select(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.recipe_id == recipe_id,
        )
    )
    favorite = result.scalar_one_or_none()

    if favorite:
        await db.delete(favorite)
        await db.flush()
        logger.info("User %s removed recipe %s from favorites", current_user.id, recipe_id)

    return SimpleOkResponse(ok=True)


@router.get("/{recipe_id}/status", response_model=FavoriteStatusOut)
async def get_favorite_status(
    recipe_id: int,
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> FavoriteStatusOut:
    """
    Check if a recipe is in the current user's favorites.
    Requires X-TG-INIT-DATA header.
    """
    result = await db.execute(
        select(Favorite).where(
            Favorite.user_id == current_user.id,
            Favorite.recipe_id == recipe_id,
        )
    )
    favorite = result.scalar_one_or_none()

    return FavoriteStatusOut(is_favorite=favorite is not None)
