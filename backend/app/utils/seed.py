"""
Seed utility — populates the database with sample categories, ingredients, and recipes.

Usage (from backend/ directory):
    python app/utils/seed.py
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models.category import Category, CategoryI18n
from app.models.ingredient import Ingredient, RecipeIngredient
from app.models.recipe import Recipe, RecipeI18n


CATEGORIES = [
    {"key": "breakfast", "ru": "Завтраки", "uz": "Nonushtalar"},
    {"key": "soups", "ru": "Супы", "uz": "Sho'rvalar"},
    {"key": "desserts", "ru": "Десерты", "uz": "Desertlar"},
]

INGREDIENTS = [
    {"id": 1, "ru": "Яйцо", "uz": "Tuxum"},
    {"id": 2, "ru": "Мука", "uz": "Un"},
    {"id": 3, "ru": "Молоко", "uz": "Sut"},
    {"id": 4, "ru": "Сахар", "uz": "Shakar"},
    {"id": 5, "ru": "Масло сливочное", "uz": "Sariyog'"},
    {"id": 6, "ru": "Картофель", "uz": "Kartoshka"},
    {"id": 7, "ru": "Морковь", "uz": "Sabzi"},
    {"id": 8, "ru": "Лук репчатый", "uz": "Piyoz"},
    {"id": 9, "ru": "Говядина", "uz": "Mol go'shti"},
    {"id": 10, "ru": "Шоколад", "uz": "Shokolad"},
    {"id": 11, "ru": "Сливки", "uz": "Qaymoq"},
]

RECIPES = [
    {
        "category_idx": 0,
        "prep_time_min": 10,
        "cook_time_min": 20,
        "difficulty": 2,
        "servings_default": 4,
        "image_url": None,
        "ru": {
            "title": "Пышные блины",
            "description": "Классические пышные блины на молоке — идеальный завтрак.",
            "steps": [
                "Смешайте муку, яйца, молоко и сахар до однородности.",
                "Разогрейте сковороду с маслом.",
                "Жарьте блины по 1-2 минуты с каждой стороны.",
                "Подавайте со сметаной или вареньем.",
            ],
        },
        "uz": {
            "title": "Qalin blinlar",
            "description": "Sutda tayyorlangan klassik qalin blinlar — nonushta uchun ideal.",
            "steps": [
                "Un, tuxum, sut va shakarni aralashtiring.",
                "Qovurilgan taxta yog' bilan qizdiring.",
                "Har tomonidan 1-2 daqiqa qovuring.",
                "Qaymoq yoki murabbo bilan bering.",
            ],
        },
        "ingredients": [
            {"idx": 0, "qty": 2, "unit": "шт", "note": None},
            {"idx": 1, "qty": 200, "unit": "г", "note": None},
            {"idx": 2, "qty": 300, "unit": "мл", "note": None},
            {"idx": 3, "qty": 2, "unit": "ст.л.", "note": None},
            {"idx": 4, "qty": 30, "unit": "г", "note": None},
        ],
    },
    {
        "category_idx": 1,
        "prep_time_min": 20,
        "cook_time_min": 60,
        "difficulty": 3,
        "servings_default": 6,
        "image_url": None,
        "ru": {
            "title": "Борщ классический",
            "description": "Наваристый борщ с говядиной и свежей зеленью.",
            "steps": [
                "Отварите говядину до готовности, снимите пену.",
                "Добавьте нарезанный картофель, варите 10 минут.",
                "Обжарьте лук и морковь, добавьте в бульон.",
                "Варите ещё 10 минут. Посолите по вкусу.",
            ],
        },
        "uz": {
            "title": "Klassik borsh",
            "description": "Mol go'shti va yashil o'tlar bilan to'yimli borsh.",
            "steps": [
                "Mol go'shtini pishguncha qaynatib, ko'pikni oling.",
                "Kartoshka qo'shing, 10 daqiqa qaynatib.",
                "Piyoz va sabzini qovuring, sho'rvaga qo'shing.",
                "Yana 10 daqiqa qaynatib, tuzlang.",
            ],
        },
        "ingredients": [
            {"idx": 8, "qty": 500, "unit": "г", "note": None},
            {"idx": 5, "qty": 3, "unit": "шт", "note": None},
            {"idx": 6, "qty": 1, "unit": "шт", "note": None},
            {"idx": 7, "qty": 1, "unit": "шт", "note": None},
        ],
    },
    {
        "category_idx": 2,
        "prep_time_min": 30,
        "cook_time_min": 40,
        "difficulty": 4,
        "servings_default": 8,
        "image_url": None,
        "ru": {
            "title": "Шоколадный торт",
            "description": "Нежный шоколадный торт со сливочным кремом.",
            "steps": [
                "Растопите шоколад со сливочным маслом.",
                "Взбейте яйца с сахаром до пышности.",
                "Добавьте муку и растопленный шоколад, перемешайте.",
                "Выпекайте при 180°C 35-40 минут.",
                "Взбейте сливки и украсьте торт.",
            ],
        },
        "uz": {
            "title": "Shokoladli tort",
            "description": "Qaymoqli krem bilan yumshoq shokoladli tort.",
            "steps": [
                "Shokolad va sariyog'ni eritib oling.",
                "Tuxum va shakarni ko'pikka qadar urting.",
                "Un va eritilgan shokoladni qo'shib aralashtiring.",
                "180°C da 35-40 daqiqa pishing.",
                "Qaymoqni urib, tortni bezang.",
            ],
        },
        "ingredients": [
            {"idx": 9, "qty": 200, "unit": "г", "note": None},
            {"idx": 4, "qty": 100, "unit": "г", "note": None},
            {"idx": 0, "qty": 3, "unit": "шт", "note": None},
            {"idx": 3, "qty": 150, "unit": "г", "note": None},
            {"idx": 1, "qty": 120, "unit": "г", "note": None},
            {"idx": 10, "qty": 200, "unit": "мл", "note": None},
        ],
    },
]


async def seed(session: AsyncSession) -> None:
    print("Seeding categories...")
    categories: list[Category] = []
    for cat_data in CATEGORIES:
        cat = Category(key=cat_data["key"])
        session.add(cat)
        await session.flush()
        session.add(CategoryI18n(category_id=cat.id, lang="ru", title=cat_data["ru"]))
        session.add(CategoryI18n(category_id=cat.id, lang="uz", title=cat_data["uz"]))
        categories.append(cat)
    await session.flush()

    print("Seeding ingredients...")
    ingredients: list[Ingredient] = []
    for ing_data in INGREDIENTS:
        ing = Ingredient(
            external_id=ing_data["id"],
            canonical_name_ru=ing_data["ru"],
            canonical_name_uz=ing_data["uz"]
        )
        session.add(ing)
        ingredients.append(ing)
    await session.flush()

    print("Seeding recipes...")
    for recipe_data in RECIPES:
        recipe = Recipe(
            category_id=categories[recipe_data["category_idx"]].id,
            prep_time_min=recipe_data["prep_time_min"],
            cook_time_min=recipe_data["cook_time_min"],
            difficulty=recipe_data["difficulty"],
            servings_default=recipe_data["servings_default"],
            image_url=recipe_data["image_url"],
        )
        session.add(recipe)
        await session.flush()

        session.add(
            RecipeI18n(
                recipe_id=recipe.id,
                lang="ru",
                title=recipe_data["ru"]["title"],
                description=recipe_data["ru"]["description"],
                steps_json=recipe_data["ru"]["steps"],
            )
        )
        session.add(
            RecipeI18n(
                recipe_id=recipe.id,
                lang="uz",
                title=recipe_data["uz"]["title"],
                description=recipe_data["uz"]["description"],
                steps_json=recipe_data["uz"]["steps"],
            )
        )

        for ing_ref in recipe_data["ingredients"]:
            session.add(
                RecipeIngredient(
                    recipe_id=recipe.id,
                    ingredient_id=ingredients[ing_ref["idx"]].id,
                    qty=ing_ref["qty"],
                    unit=ing_ref["unit"],
                    note=ing_ref["note"],
                )
            )

    await session.commit()
    print("Done! Seeded 3 categories, 11 ingredients, 3 recipes.")


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed(session)


if __name__ == "__main__":
    asyncio.run(main())
