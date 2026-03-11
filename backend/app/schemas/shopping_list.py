from datetime import datetime
from pydantic import BaseModel, Field


class ShoppingListItemOut(BaseModel):
    id: int
    ingredient_id: int
    name: str
    qty: float | None
    unit: str | None
    note: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AddFromRecipeResponse(BaseModel):
    added_count: int
    ok: bool = True
