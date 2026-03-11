import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import get_current_user_from_webapp
from app.models.ingredient import RecipeIngredient
from app.models.recipe import Recipe
from app.models.shopping_list import ShoppingListItem
from app.models.user import User
from app.schemas.shopping_list import AddFromRecipeResponse, ShoppingListItemOut

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/shopping-list", tags=["shopping-list"])


@router.post("/add-from-recipe/{recipe_id}", response_model=AddFromRecipeResponse)
async def add_from_recipe(
    recipe_id: int,
    multiplier: Annotated[float, Query(ge=0.25, le=10.0)] = 1.0,
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> AddFromRecipeResponse:
    """
    Add all ingredients from a recipe to the shopping list, applying a multiplier.
    If an ingredient with the same unit and note already exists, sums the quantities.
    """
    # 1. Get recipe ingredients
    result = await db.execute(
        select(Recipe)
        .where(Recipe.id == recipe_id)
        .options(
            selectinload(Recipe.recipe_ingredients).selectinload(RecipeIngredient.ingredient)
        )
    )
    recipe = result.scalar_one_or_none()

    if not recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found",
        )

    added_count = 0
    for ri in recipe.recipe_ingredients:
        # Calculate scaled quantity
        scaled_qty = ri.qty * multiplier if ri.qty is not None else None

        # Check if identical item already in shopping list (same ingredient, unit, and note)
        existing_stmt = select(ShoppingListItem).where(
            ShoppingListItem.user_id == current_user.id,
            ShoppingListItem.ingredient_id == ri.ingredient_id,
            ShoppingListItem.unit == ri.unit,
            ShoppingListItem.note == ri.note,
        )
        existing_result = await db.execute(existing_stmt)
        existing_item = existing_result.scalar_one_or_none()

        if existing_item:
            # Update existing item quantity
            if existing_item.qty is not None and scaled_qty is not None:
                existing_item.qty += scaled_qty
            # if one is null, we keep it as it is (usually null means "to taste")
        else:
            # Create new item
            new_item = ShoppingListItem(
                user_id=current_user.id,
                ingredient_id=ri.ingredient_id,
                qty=scaled_qty,
                unit=ri.unit,
                note=ri.note,
            )
            db.add(new_item)
        
        added_count += 1

    await db.flush()
    logger.info(
        "User %s added %d items from recipe %s (multiplier %.2f) to shopping list",
        current_user.id,
        added_count,
        recipe_id,
        multiplier,
    )

    return AddFromRecipeResponse(added_count=added_count)


@router.get("", response_model=list[ShoppingListItemOut])
async def get_shopping_list(
    current_user: User = Depends(get_current_user_from_webapp),
    db: AsyncSession = Depends(get_db),
) -> list[ShoppingListItemOut]:
    """
    Returns the current user's shopping list items.
    """
    stmt = (
        select(ShoppingListItem)
        .where(ShoppingListItem.user_id == current_user.id)
        .options(selectinload(ShoppingListItem.ingredient))
        .order_by(ShoppingListItem.created_at.desc())
    )
    result = await db.execute(stmt)
    items = result.scalars().all()

    # Note: we should handle translations for ingredient names if needed.
    # For now we use the raw model.
    output = []
    for item in items:
        output.append(
            ShoppingListItemOut(
                id=item.id,
                ingredient_id=item.ingredient_id,
                name=item.ingredient.canonical_name_ru, # Default to RU
                qty=item.qty,
                unit=item.unit,
                note=item.note,
                created_at=item.created_at,
            )
        )
    return output
