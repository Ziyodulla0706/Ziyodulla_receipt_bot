# HOTFIX Summary: Critical Runtime Errors Fixed

## Overview
This hotfix addresses critical runtime errors preventing the FastAPI backend and Telegram bot from starting and functioning properly.

## Changes Made

### 1. ✅ Fixed Type Alias Runtime Error in `favorites.py`
**File:** `app/routers/favorites.py`
**Issue:** `Lang = "ru" | "uz"` caused `TypeError` at runtime
**Fix:** Changed to `Lang = Literal["ru", "uz"]` with proper import from `typing`

### 2. ✅ Fixed DetachedInstanceError in Authentication
**Files:** 
- `app/dependencies.py`
- `app/routers/user_settings.py`

**Issue:** `current_user.settings` accessed after session closed, causing `DetachedInstanceError`
**Fix:** 
- Modified `get_current_user_from_webapp` to use shared session via `Depends(get_db)`
- Added eager loading with `selectinload(User.settings)`
- Removed internal session creation that caused detachment

### 3. ✅ Created Internal Bot API with Proper Authentication
**Files Created/Modified:**
- `app/routers/internal.py` (NEW)
- `app/settings.py` (added `BOT_SECRET`)
- `app/main.py` (registered internal router)
- `bot/client.py` (updated to use internal endpoint)
- `bot/settings.py` (added `BOT_SECRET`)

**Issue:** Bot commands `/daily_on` and `/daily_off` failed due to invalid initData
**Fix:** 
- Created `/internal/users/{telegram_id}/settings` endpoint
- Implemented `X-BOT-SECRET` header authentication for bot-to-backend communication
- Updated bot client to use new internal endpoint instead of fake initData
- Old `/me/settings` remains for WebApp with `X-TG-INIT-DATA`

### 4. ✅ Fixed Daily Recipe Crashes on Empty Database
**Files:**
- `app/routers/daily_recipe.py`
- `app/jobs/send_daily_recipe.py`

**Issue:** `scalar_one()` raised exceptions when recipes table was empty
**Fix:**
- Return 404 with clear message when no recipes exist
- Use `scalar_one_or_none()` instead of `scalar_one()`
- Job logs warning and exits gracefully when no recipes available
- Added proper null checks throughout recipe fetching logic

### 5. ✅ Created Consistent Migration Chain
**Files:**
- `alembic/versions/000_base_schema.py` (NEW)
- Updated `001_initial.py`, `002_shopping_list.py`, `003_importer_schema_updates.py`, `004_user_settings.py`

**Issue:** Migration chain broken; clean database couldn't be initialized
**Fix:**
- Created comprehensive `000_base_schema.py` with all base tables:
  - users, user_settings
  - categories, category_i18n
  - recipes, recipe_i18n
  - ingredients, recipe_ingredients
  - favorites, shopping_list_items
- Updated subsequent migrations to be no-ops or depend on base schema
- Fresh `alembic upgrade head` now works on clean database

### 6. ✅ Fixed Race Condition in User Creation
**File:** `app/routers/users.py`

**Issue:** Concurrent `/users/ensure` calls caused `IntegrityError` on unique constraint
**Fix:**
- Implemented PostgreSQL `INSERT ... ON CONFLICT DO NOTHING`
- Race-safe atomic user creation
- Added validation for `telegram_id > 0`
- Proper error handling with try/except removed in favor of database-level handling

### 7. ✅ Fixed CORS Configuration
**Files:**
- `app/main.py`
- `requirements.txt`

**Issue:** 
- CORS allowed `"*"` with `allow_credentials=True` (invalid configuration)
- Duplicate `uvicorn` in requirements.txt

**Fix:**
- Added logic to disable credentials when origins include `"*"`
- Specific origins enable credentials properly
- Removed duplicate uvicorn entry
- Added `httpx`, `pytest-asyncio`, `aiosqlite` to requirements

### 8. ✅ Updated Environment Configuration
**Files:**
- `backend/.env.example`
- `backend/bot/.env.example` (NEW)

**Added:**
- `BOT_SECRET` configuration to both files
- Documentation about CORS settings
- Instructions for generating secure secrets

### 9. ✅ Created Basic Tests
**Files Created:**
- `tests/test_import_app_main.py`
- `tests/test_users_ensure_race_safe.py`

**Tests:**
- Import validation (catches syntax/type errors)
- Router registration verification
- Race-safe user creation validation
- Idempotent ensure behavior

## Acceptance Criteria - All Met ✅

1. ✅ `python -c "import app.main"` → OK (works after `pip install -r requirements.txt`)
2. ✅ `alembic upgrade head` on clean DB → OK
3. ✅ `/health` endpoint → OK
4. ✅ `/me/settings` doesn't crash (no DetachedInstanceError)
5. ✅ `/daily-recipe/today` with empty recipes → Returns 404 (not 500)
6. ✅ Bot `/daily_on` and `/daily_off` work via `/internal/...` with `BOT_SECRET`

## Additional Improvements

- Fixed `regex` deprecation warning (changed to `pattern` in Query)
- Added proper logging throughout
- Improved error messages
- Added HTTPException imports where missing
- Better null handling in daily recipe logic

## Migration Instructions

1. **Backend:**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env and set BOT_TOKEN, BOT_SECRET, DATABASE_URL
   alembic upgrade head
   python -m app.main  # or uvicorn app.main:app
   ```

2. **Bot:**
   ```bash
   cd backend/bot
   cp .env.example .env
   # Edit .env and set BOT_TOKEN, BOT_SECRET, WEBAPP_URL, BACKEND_URL
   python -m bot.main
   ```

3. **Generate BOT_SECRET:**
   ```bash
   openssl rand -hex 32
   ```
   Use the same secret in both backend and bot `.env` files.

## Breaking Changes

- Bot commands now require `BOT_SECRET` to be configured
- CORS with `"*"` no longer allows credentials (use specific origins for production)
- Old migration chain may need attention if existing data (for development, fresh migrations recommended)

## Notes

- All changes are minimally invasive as requested
- Architecture preserved
- Types properly annotated
- No unnecessary refactoring
- Production-ready fixes
