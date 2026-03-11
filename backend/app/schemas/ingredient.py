from pydantic import BaseModel


class IngredientOut(BaseModel):
    id: int
    canonical_name_ru: str
    canonical_name_uz: str

    model_config = {"from_attributes": True}


class RecipeIngredientOut(BaseModel):
    ingredient_id: int
    name: str
    qty: float | None = None
    unit: str | None = None
    note: str | None = None

    model_config = {"from_attributes": True}
