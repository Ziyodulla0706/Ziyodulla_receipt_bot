from pydantic import BaseModel


class CategoryOut(BaseModel):
    id: int
    title: str

    model_config = {"from_attributes": True}
