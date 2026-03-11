from pydantic import BaseModel


class DailyRecipeOut(BaseModel):
    id: int
    title: str
    description: str | None
    image_url: str | None
    prep_time_min: int
    cook_time_min: int
    difficulty: int
