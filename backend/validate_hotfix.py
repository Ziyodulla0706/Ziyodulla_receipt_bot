#!/usr/bin/env python3
"""
Quick validation script to check if the hotfix was applied correctly.
Run from the backend/ directory: python validate_hotfix.py
"""

import sys
from pathlib import Path


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists."""
    if Path(filepath).exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description} MISSING: {filepath}")
        return False


def check_file_contains(filepath: str, text: str, description: str) -> bool:
    """Check if a file contains specific text."""
    try:
        content = Path(filepath).read_text()
        if text in content:
            print(f"✅ {description}")
            return True
        else:
            print(f"❌ {description} - text not found")
            return False
    except Exception as e:
        print(f"❌ {description} - error reading file: {e}")
        return False


def main():
    print("=" * 60)
    print("Hotfix Validation Script")
    print("=" * 60)
    
    checks = []
    
    # 1. Check new files exist
    print("\n1️⃣  Checking new files...")
    checks.append(check_file_exists(
        "app/routers/internal.py",
        "Internal router"
    ))
    checks.append(check_file_exists(
        "alembic/versions/000_base_schema.py",
        "Base migration"
    ))
    checks.append(check_file_exists(
        "tests/test_import_app_main.py",
        "Import test"
    ))
    checks.append(check_file_exists(
        "tests/test_users_ensure_race_safe.py",
        "Race test"
    ))
    checks.append(check_file_exists(
        "bot/.env.example",
        "Bot env example"
    ))
    checks.append(check_file_exists(
        "pytest.ini",
        "Pytest config"
    ))
    
    # 2. Check fixes in files
    print("\n2️⃣  Checking code fixes...")
    checks.append(check_file_contains(
        "app/routers/favorites.py",
        "from typing import Literal",
        "Literal import in favorites.py"
    ))
    checks.append(check_file_contains(
        "app/routers/favorites.py",
        'Lang = Literal["ru", "uz"]',
        "Literal type alias in favorites.py"
    ))
    checks.append(check_file_contains(
        "app/dependencies.py",
        "Depends(get_db)",
        "Shared session in dependencies.py"
    ))
    checks.append(check_file_contains(
        "app/dependencies.py",
        "selectinload(User.settings)",
        "Eager loading in dependencies.py"
    ))
    checks.append(check_file_contains(
        "app/routers/users.py",
        "on_conflict_do_nothing",
        "ON CONFLICT in users.py"
    ))
    checks.append(check_file_contains(
        "app/settings.py",
        "BOT_SECRET",
        "BOT_SECRET in settings.py"
    ))
    checks.append(check_file_contains(
        "bot/settings.py",
        "BOT_SECRET",
        "BOT_SECRET in bot settings.py"
    ))
    checks.append(check_file_contains(
        "app/main.py",
        "internal.router",
        "Internal router registered"
    ))
    checks.append(check_file_contains(
        "bot/client.py",
        "/internal/users/",
        "Internal endpoint in bot client"
    ))
    checks.append(check_file_contains(
        "bot/client.py",
        "X-BOT-SECRET",
        "BOT_SECRET header in bot client"
    ))
    
    # 3. Check daily recipe fixes
    print("\n3️⃣  Checking daily recipe fixes...")
    checks.append(check_file_contains(
        "app/routers/daily_recipe.py",
        "HTTPException",
        "HTTPException import in daily_recipe.py"
    ))
    checks.append(check_file_contains(
        "app/routers/daily_recipe.py",
        "HTTP_404_NOT_FOUND",
        "404 handling in daily_recipe.py"
    ))
    checks.append(check_file_contains(
        "app/jobs/send_daily_recipe.py",
        "if total_recipes == 0:",
        "Empty check in send_daily_recipe.py"
    ))
    
    # 4. Check requirements.txt
    print("\n4️⃣  Checking requirements.txt...")
    try:
        req_content = Path("requirements.txt").read_text()
        uvicorn_count = req_content.count("uvicorn")
        if uvicorn_count == 1:
            print(f"✅ No duplicate uvicorn in requirements.txt")
            checks.append(True)
        else:
            print(f"❌ Duplicate uvicorn entries found: {uvicorn_count}")
            checks.append(False)
        
        checks.append(check_file_contains(
            "requirements.txt",
            "pytest-asyncio",
            "pytest-asyncio in requirements.txt"
        ))
        checks.append(check_file_contains(
            "requirements.txt",
            "httpx",
            "httpx in requirements.txt"
        ))
    except Exception as e:
        print(f"❌ Error reading requirements.txt: {e}")
        checks.append(False)
    
    # 5. Check .env.example files
    print("\n5️⃣  Checking .env.example files...")
    checks.append(check_file_contains(
        ".env.example",
        "BOT_SECRET",
        "BOT_SECRET in backend .env.example"
    ))
    checks.append(check_file_contains(
        "bot/.env.example",
        "BOT_SECRET",
        "BOT_SECRET in bot .env.example"
    ))
    
    # Summary
    print("\n" + "=" * 60)
    passed = sum(checks)
    total = len(checks)
    print(f"Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n✅ All checks passed! Hotfix successfully applied.")
        print("\nNext steps:")
        print("1. pip install -r requirements.txt")
        print("2. Configure .env files (copy from .env.example)")
        print("3. alembic upgrade head")
        print("4. Run tests: pytest")
        print("5. Start backend: uvicorn app.main:app --reload")
        print("6. Start bot: python -m bot.main")
        return 0
    else:
        print(f"\n❌ {total - passed} checks failed. Review the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
