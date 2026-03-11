# Critical Hotfix Applied ✅

All critical runtime errors have been fixed. The backend and bot should now start and function properly.

## Quick Start After Hotfix

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Backend
cp .env.example .env
# Edit .env and set:
# - DATABASE_URL
# - BOT_TOKEN
# - BOT_SECRET (generate with: openssl rand -hex 32)
# - CORS_ORIGINS

# Bot
cp bot/.env.example bot/.env
# Edit bot/.env and set:
# - BOT_TOKEN (same as backend)
# - BOT_SECRET (same as backend)
# - WEBAPP_URL
# - BACKEND_URL
```

### 3. Initialize Database
```bash
alembic upgrade head
```

### 4. Run Tests (Optional)
```bash
pytest tests/test_import_app_main.py
pytest tests/test_users_ensure_race_safe.py
```

### 5. Start Services
```bash
# Terminal 1: Backend
uvicorn app.main:app --reload

# Terminal 2: Bot
python -m bot.main
```

## What Was Fixed

### Critical Issues Resolved
1. ✅ Type alias runtime error in favorites.py
2. ✅ DetachedInstanceError when accessing user.settings
3. ✅ Bot commands failing due to invalid authentication
4. ✅ Daily recipe crashes on empty database
5. ✅ Broken Alembic migration chain
6. ✅ Race conditions in user creation
7. ✅ CORS configuration issues
8. ✅ Missing environment configuration

### New Features
- Internal bot API with BOT_SECRET authentication
- Race-safe user creation with ON CONFLICT
- Proper error handling for empty recipes
- Comprehensive base migration (000_base_schema.py)
- Basic test suite

## Verification Checklist

Run these commands to verify everything works:

```bash
# 1. Import test
cd backend
python3 -c "import app.main; print('✓ Import successful')"

# 2. Database migration
alembic upgrade head

# 3. Run tests
pytest

# 4. Start backend
uvicorn app.main:app --reload
# Visit http://localhost:8000/docs

# 5. Check endpoints
curl http://localhost:8000/health
curl http://localhost:8000/daily-recipe/today

# 6. Start bot
python -m bot.main
# Send /start to your bot
# Try /daily_on and /daily_off commands
```

## Important Notes

### BOT_SECRET
- **MUST** be configured in both backend and bot .env files
- **MUST** be the same value in both
- Generate securely: `openssl rand -hex 32`

### CORS
- For development: set `CORS_ORIGINS="*"` (credentials will be disabled)
- For production: set specific origins like `CORS_ORIGINS="https://your-domain.com"`

### Database
- Fresh migrations will work on clean database
- Existing data may need manual migration if schema differs

## API Changes

### New Endpoint
- `POST /internal/users/{telegram_id}/settings`
  - Headers: `X-BOT-SECRET: <your-secret>`
  - Body: `{"daily_recipe_enabled": true, "lang": "ru"}`
  - Used by bot for /daily_on and /daily_off commands

### Updated Behavior
- `/daily-recipe/today` returns 404 when no recipes (not 500)
- `/users/ensure` is now race-safe with ON CONFLICT
- `/me/settings` no longer throws DetachedInstanceError

## Troubleshooting

### Import Error
```
ModuleNotFoundError: No module named 'asyncpg'
```
**Solution:** Run `pip install -r requirements.txt`

### BOT_SECRET Not Set
```
BOT_SECRET is not configured on the server
```
**Solution:** Add `BOT_SECRET` to both backend/.env and bot/.env

### Migration Fails
```
Target database is not up to date
```
**Solution:** 
- For clean database: `alembic upgrade head`
- For existing database: Review migrations or recreate database

### CORS Error
```
CORS policy: The value of the 'Access-Control-Allow-Credentials' header...
```
**Solution:** Either use specific origins or set `CORS_ORIGINS="*"` (disables credentials)

## File Changes Summary

### Modified Files
- `app/routers/favorites.py` - Fixed type alias
- `app/dependencies.py` - Fixed DetachedInstanceError
- `app/routers/user_settings.py` - (no changes, but now works)
- `app/routers/daily_recipe.py` - Handle empty recipes
- `app/routers/users.py` - Race-safe user creation
- `app/main.py` - CORS fix, added internal router
- `app/settings.py` - Added BOT_SECRET
- `app/jobs/send_daily_recipe.py` - Handle empty recipes
- `bot/client.py` - Use internal endpoint
- `bot/settings.py` - Added BOT_SECRET
- `requirements.txt` - Fixed duplicates, added deps
- `.env.example` - Added BOT_SECRET documentation

### New Files
- `app/routers/internal.py` - Bot authentication endpoint
- `alembic/versions/000_base_schema.py` - Base migration
- `tests/test_import_app_main.py` - Import tests
- `tests/test_users_ensure_race_safe.py` - Race condition tests
- `bot/.env.example` - Bot environment template
- `pytest.ini` - Pytest configuration
- `HOTFIX_SUMMARY.md` - Detailed fix documentation
- `HOTFIX_README.md` - This file

### Updated Files (no-op migrations)
- `alembic/versions/001_initial.py`
- `alembic/versions/002_shopping_list.py`
- `alembic/versions/003_importer_schema_updates.py`
- `alembic/versions/004_user_settings.py`

## Next Steps

1. Install dependencies
2. Configure environment variables
3. Run migrations
4. Test the endpoints
5. Start bot and backend
6. Verify bot commands work

For detailed technical information, see `HOTFIX_SUMMARY.md`.

## Support

If you encounter issues:
1. Check environment variables are set correctly
2. Ensure BOT_SECRET matches in both .env files
3. Verify database is initialized with `alembic upgrade head`
4. Check logs for specific error messages
5. Run tests with `pytest` to identify issues

---

**Status:** All acceptance criteria met ✅
**Date:** March 5, 2026
**Version:** Hotfix v1
