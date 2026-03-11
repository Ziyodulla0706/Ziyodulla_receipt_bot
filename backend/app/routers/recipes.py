from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.ingredient import RecipeIngredient
from app.models.recipe import Recipe, RecipeI18n
from app.schemas.ingredient import RecipeIngredientOut
from app.schemas.recipe import RecipeDetailOut, RecipeListItem

router = APIRouter(prefix="/recipes", tags=["recipes"])

Lang = Literal["ru", "uz"]


def _pick_translation(translations: list[RecipeI18n], lang: str) -> RecipeI18n | None:
    return next((t for t in translations if t.lang == lang), None)


def _build_ingredient_out(ri: RecipeIngredient, lang: str) -> RecipeIngredientOut:
    name = (
        ri.ingredient.canonical_name_ru if lang == "ru" else ri.ingredient.canonical_name_uz
    )
    return RecipeIngredientOut(
        ingredient_id=ri.ingredient_id,
        name=name,
        qty=ri.qty,
        unit=ri.unit,
        note=ri.note,
    )


@router.get("", response_model=list[RecipeListItem])
async def list_recipes(
    lang: Lang = "ru",
    category_id: int | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[RecipeListItem]:
    stmt = select(Recipe).options(selectinload(Recipe.translations))

    if category_id is not None:
        stmt = stmt.where(Recipe.category_id == category_id)

    stmt = stmt.order_by(Recipe.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(stmt)
    recipes = result.scalars().all()

    output: list[RecipeListItem] = []
    for recipe in recipes:
        translation = _pick_translation(recipe.translations, lang)
        if translation is None:
            continue
        output.append(
            RecipeListItem(
                id=recipe.id,
                title=translation.title,
                image_url=recipe.image_url,
                total_time=recipe.prep_time_min + recipe.cook_time_min,
                difficulty=recipe.difficulty,
                servings_default=recipe.servings_default,
            )
        )

    return output


@router.get("/{recipe_id}", response_model=RecipeDetailOut)
async def get_recipe(
    recipe_id: int,
    lang: Lang = "ru",
    db: AsyncSession = Depends(get_db),
) -> RecipeDetailOut:
    result = await db.execute(
        select(Recipe)
        .where(Recipe.id == recipe_id)
        .options(
            selectinload(Recipe.translations),
            selectinload(Recipe.recipe_ingredients).selectinload(RecipeIngredient.ingredient),
        )
    )
    recipe = result.scalar_one_or_none()

    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    translation = _pick_translation(recipe.translations, lang)
    if translation is None:
        raise HTTPException(status_code=404, detail=f"Recipe has no '{lang}' translation")

    ingredients = [_build_ingredient_out(ri, lang) for ri in recipe.recipe_ingredients]

    return RecipeDetailOut(
        id=recipe.id,
        category_id=recipe.category_id,
        prep_time_min=recipe.prep_time_min,
        cook_time_min=recipe.cook_time_min,
        total_time=recipe.prep_time_min + recipe.cook_time_min,
        difficulty=recipe.difficulty,
        servings_default=recipe.servings_default,
        image_url=recipe.image_url,
        created_at=recipe.created_at,
        title=translation.title,
        description=translation.description,
        steps=translation.steps_json,
        ingredients=ingredients,
    )
