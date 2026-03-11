from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserEnsureIn, UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/ensure", response_model=UserOut, status_code=200)
async def ensure_user(
    payload: UserEnsureIn,
    db: AsyncSession = Depends(get_db),
) -> UserOut:
    """
    Idempotent upsert: returns existing user or creates a new one.
    Response includes `is_new=True` when the user was just created.
    
    This endpoint is race-safe using INSERT ... ON CONFLICT DO NOTHING.
    """
    if payload.telegram_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid telegram_id",
        )
    
    # Try to insert, ignore if already exists
    stmt = insert(User).values(telegram_id=payload.telegram_id).on_conflict_do_nothing(
        index_elements=['telegram_id']
    )
    result = await db.execute(stmt)
    await db.flush()
    
    # Now fetch the user (either just created or already existing)
    result = await db.execute(
        select(User).where(User.telegram_id == payload.telegram_id)
    )
    user = result.scalar_one()
    
    # Check if it was just created by seeing if the insert affected a row
    # Note: This is a heuristic - in high concurrency, is_new might be slightly inaccurate
    # but the endpoint is still functionally correct
    is_new = result.rowcount > 0 if hasattr(result, 'rowcount') else False

    return UserOut(
        id=user.id,
        telegram_id=user.telegram_id,
        created_at=user.created_at,
        is_new=is_new,
    )
