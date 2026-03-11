from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.recipe import RecipeListItem
from app.services.search_service import search_recipes

router = APIRouter(prefix="/search", tags=["search"])

Lang = Literal["ru", "uz"]


@router.get("", response_model=list[RecipeListItem])
async def search(
    lang: Lang = "ru",
    q: str = Query(default=""),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[RecipeListItem]:
    return await search_recipes(db=db, q=q, lang=lang, limit=limit, offset=offset)
