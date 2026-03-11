from pydantic import BaseModel, ConfigDict


class UserSettingsIn(BaseModel):
    daily_recipe_enabled: bool
    lang: str | None = None


class UserSettingsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lang: str
    daily_recipe_enabled: bool
