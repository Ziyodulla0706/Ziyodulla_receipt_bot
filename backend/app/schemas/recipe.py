from datetime import datetime
from typing import Any

from pydantic import BaseModel

from app.schemas.ingredient import RecipeIngredientOut


class RecipeListItem(BaseModel):
    id: int
    title: str
    image_url: str | None = None
    total_time: int
    difficulty: int
    servings_default: int

    model_config = {"from_attributes": True}


class RecipeDetailOut(BaseModel):
    id: int
    category_id: int | None = None
    prep_time_min: int
    cook_time_min: int
    total_time: int
    difficulty: int
    servings_default: int
    image_url: str | None = None
    created_at: datetime
    title: str
    description: str | None = None
    steps: list[Any]
    ingredients: list[RecipeIngredientOut]

    model_config = {"from_attributes": True}
