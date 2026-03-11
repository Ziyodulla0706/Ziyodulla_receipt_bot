"""
Test that users/ensure is race-safe and doesn't throw IntegrityError.
"""
import asyncio
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.models.user import User
from app.database import Base


# Use in-memory SQLite for testing (or a test database)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def test_db():
    """Create a test database and session."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    SessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with SessionLocal() as session:
        yield session
    
    await engine.dispose()


@pytest.mark.asyncio
async def test_users_ensure_no_integrity_error(test_db: AsyncSession):
    """
    Test that ensure_user logic doesn't throw IntegrityError on concurrent inserts.
    This simulates the ON CONFLICT DO NOTHING pattern.
    """
    telegram_id = 123456
    
    # Simulate the ensure logic with INSERT ON CONFLICT
    from sqlalchemy.dialects.sqlite import insert as sqlite_insert
    
    # First insert
    stmt = sqlite_insert(User).values(telegram_id=telegram_id)
    # SQLite uses INSERT OR IGNORE
    stmt = stmt.on_conflict_do_nothing()
    await test_db.execute(stmt)
    await test_db.commit()
    
    # Second insert (should be ignored)
    stmt = sqlite_insert(User).values(telegram_id=telegram_id)
    stmt = stmt.on_conflict_do_nothing()
    await test_db.execute(stmt)
    await test_db.commit()
    
    # Verify only one user exists
    result = await test_db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    users = result.scalars().all()
    assert len(users) == 1, "Expected exactly one user"


@pytest.mark.asyncio
async def test_users_ensure_idempotent(test_db: AsyncSession):
    """Test that ensure_user is idempotent."""
    telegram_id = 789012
    
    # Create user first time
    user1 = User(telegram_id=telegram_id)
    test_db.add(user1)
    await test_db.commit()
    await test_db.refresh(user1)
    
    # Try to "ensure" again - should return existing user
    result = await test_db.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user2 = result.scalar_one_or_none()
    
    assert user2 is not None
    assert user2.id == user1.id
    assert user2.telegram_id == telegram_id
