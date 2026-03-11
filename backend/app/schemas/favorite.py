from pydantic import BaseModel


class FavoriteRecipeListItem(BaseModel):
    """Recipe item in favorites list (same structure as RecipeListItem)."""

    id: int
    title: str
    image_url: str | None
    total_time: int
    difficulty: int
    servings_default: int

    model_config = {"from_attributes": True}


class FavoriteStatusOut(BaseModel):
    """Response for GET /favorites/{recipe_id}/status."""

    is_favorite: bool


class SimpleOkResponse(BaseModel):
    """Generic ok response."""

    ok: bool = True
