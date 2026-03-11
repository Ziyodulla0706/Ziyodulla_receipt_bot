from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.recipe import Recipe, RecipeI18n
from app.schemas.recipe import RecipeListItem


async def search_recipes(
    db: AsyncSession,
    q: str,
    lang: str,
    limit: int = 20,
    offset: int = 0,
) -> list[RecipeListItem]:
    if not q.strip():
        return []

    pattern = f"%{q.strip()}%"

    stmt = (
        select(Recipe)
        .join(Recipe.translations)
        .where(
            RecipeI18n.lang == lang,
            RecipeI18n.title.ilike(pattern) | RecipeI18n.description.ilike(pattern),
        )
        .options(selectinload(Recipe.translations))
        .order_by(Recipe.created_at.desc())
        .limit(limit)
        .offset(offset)
        .distinct()
    )

    result = await db.execute(stmt)
    recipes = result.scalars().all()

    output: list[RecipeListItem] = []
    for recipe in recipes:
        translation = next((t for t in recipe.translations if t.lang == lang), None)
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
