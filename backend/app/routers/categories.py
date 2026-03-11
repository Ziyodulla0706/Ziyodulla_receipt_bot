from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.category import Category, CategoryI18n
from app.schemas.category import CategoryOut

router = APIRouter(prefix="/categories", tags=["categories"])

Lang = Literal["ru", "uz"]


@router.get("", response_model=list[CategoryOut])
async def list_categories(
    lang: Lang = "ru",
    db: AsyncSession = Depends(get_db),
) -> list[CategoryOut]:
    result = await db.execute(
        select(Category).options(selectinload(Category.translations))
    )
    categories = result.scalars().all()

    output: list[CategoryOut] = []
    for cat in categories:
        translation = next((t for t in cat.translations if t.lang == lang), None)
        if translation:
            output.append(CategoryOut(id=cat.id, title=translation.title))

    return output
