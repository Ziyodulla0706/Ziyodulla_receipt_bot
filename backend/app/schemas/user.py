from datetime import datetime

from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    telegram_id: int
    created_at: datetime
    is_new: bool = False

    model_config = {"from_attributes": True}


class UserEnsureIn(BaseModel):
    telegram_id: int
