import argparse
import asyncio
import json
import os
import sys
from typing import Dict, List, Any, Optional

# Add the parent directory of 'app' to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.database import AsyncSessionLocal
from app.models.category import Category, CategoryI18n
from app.models.ingredient import Ingredient, RecipeIngredient
from app.models.recipe import Recipe, RecipeI18n
from .helpers import load_json
from .report import ImportReporter, JsonlLogger
from .validate_recipes_json import RecipeValidator

class RecipeImporter:
    def __init__(self, recipes_path: str, ingredients_path: str, categories_path: str, dry_run: bool = False):
        self.recipes_path = recipes_path
        self.ingredients_path = ingredients_path
        self.categories_path = categories_path
        self.dry_run = dry_run
        self.reporter = ImportReporter()
        self.logger = JsonlLogger("logs/import")
        self.category_map = {} # key -> id
        self.ingredient_map = {} # external_id -> id

    async def run(self):
        try:
            recipes_data = load_json(self.recipes_path)
            categories_data = load_json(self.categories_path)
            ingredients_data = load_json(self.ingredients_path)
        except Exception as e:
            print(f"Error loading files: {e}")
            return

        async with AsyncSessionLocal() as session:
            await self._import_categories(session, categories_data)
            await self._import_ingredients(session, ingredients_data)
            await self._import_recipes(session, recipes_data)
            
            if not self.dry_run:
                await session.commit()
                print("Import committed!")
            else:
                await session.rollback()
                print("Dry run: Rolled back changes.")

        self.reporter.save_report()

    async def _import_categories(self, session: AsyncSession, categories: List[Dict]):
        print(f"Importing {len(categories)} categories...")
        for cat_data in categories:
            key = cat_data['key']
            # Find or create category
            stmt = select(Category).where(Category.key == key)
            result = await session.execute(stmt)
            cat = result.scalar_one_or_none()

            if not cat:
                cat = Category(key=key)
                session.add(cat)
                await session.flush()
                self.reporter.categories_added += 1
            else:
                self.reporter.categories_updated += 1
            
            self.category_map[key] = cat.id

            # Upsert i18n
            for lang in ['ru', 'uz']:
                title = cat_data.get(f'title_{lang}')
                if not title: continue
                
                stmt_i18n = select(CategoryI18n).where(CategoryI18n.category_id == cat.id, CategoryI18n.lang == lang)
                result_i18n = await session.execute(stmt_i18n)
                i18n = result_i18n.scalar_one_or_none()
                
                if i18n:
                    i18n.title = title
                else:
                    session.add(CategoryI18n(category_id=cat.id, lang=lang, title=title))
        await session.flush()

    async def _import_ingredients(self, session: AsyncSession, ingredients: List[Dict]):
        print(f"Importing {len(ingredients)} ingredients...")
        for ing_data in ingredients:
            ext_id = ing_data['id']
            stmt = select(Ingredient).where(Ingredient.external_id == ext_id)
            result = await session.execute(stmt)
            ing = result.scalar_one_or_none()

            if not ing:
                ing = Ingredient(
                    external_id=ext_id,
                    canonical_name_ru=ing_data['name_ru'],
                    canonical_name_uz=ing_data['name_uz']
                )
                session.add(ing)
                await session.flush()
                self.reporter.ingredients_added += 1
            else:
                ing.canonical_name_ru = ing_data['name_ru']
                ing.canonical_name_uz = ing_data['name_uz']
                self.reporter.ingredients_updated += 1
            
            self.ingredient_map[ext_id] = ing.id
        await session.flush()

    async def _import_recipes(self, session: AsyncSession, recipes: List[Dict]):
        print(f"Importing {len(recipes)} recipes...")
        for idx, r_data in enumerate(recipes):
            title_ru = r_data['title_ru']
            
            # Check for duplicate title_ru
            stmt = select(RecipeI18n).where(RecipeI18n.lang == 'ru', RecipeI18n.title == title_ru)
            result = await session.execute(stmt)
            if result.scalar_one_or_none():
                self.reporter.log_skip(title_ru, "duplicate_title", idx)
                self.logger.log("WARNING", "skip", title_ru, "Duplicate title found in DB", idx)
                continue

            # Create Recipe
            cat_id = self.category_map.get(r_data['category_key'])
            if not cat_id:
                self.reporter.log_skip(title_ru, "missing_category_id", idx)
                self.logger.log("ERROR", "skip", title_ru, f"Category key {r_data['category_key']} not found", idx)
                continue

            recipe = Recipe(
                category_id=cat_id,
                prep_time_min=r_data['prep_time_min'],
                cook_time_min=r_data['cook_time_min'],
                difficulty=r_data['difficulty'],
                servings_default=r_data['servings_default'],
                image_url=None # Placeholder for image_prompt logic later
            )
            session.add(recipe)
            await session.flush()

            # Add i18n
            session.add(RecipeI18n(
                recipe_id=recipe.id,
                lang='ru',
                title=title_ru,
                description=r_data.get('description_ru'),
                steps_json=r_data.get('steps_ru', [])
            ))
            session.add(RecipeI18n(
                recipe_id=recipe.id,
                lang='uz',
                title=r_data['title_uz'],
                description=r_data.get('description_uz'),
                steps_json=r_data.get('steps_uz', [])
            ))

            # Add ingredients
            for ing_ref in r_data.get('ingredients', []):
                ext_ing_id = ing_ref['ingredient_id']
                db_ing_id = self.ingredient_map.get(ext_ing_id)
                if not db_ing_id:
                    # Should not happen if ingredients file is complete
                    self.logger.log("ERROR", "ingredient_missing", title_ru, f"Ingredient {ext_ing_id} missing", idx)
                    continue
                
                # Combine notes: preference to ru
                note = ing_ref.get('note_ru') or ing_ref.get('note_uz')
                
                session.add(RecipeIngredient(
                    recipe_id=recipe.id,
                    ingredient_id=db_ing_id,
                    qty=ing_ref.get('qty'),
                    unit=ing_ref.get('unit'),
                    note=note
                ))
            
            self.reporter.recipes_added += 1
            self.logger.log("INFO", "imported", title_ru, "Recipe successfully imported", idx)

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recipes", required=True)
    parser.add_argument("--ingredients", required=True)
    parser.add_argument("--categories", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-validation", action="store_true")
    args = parser.parse_args()

    if not args.skip_validation:
        print("Running validation first...")
        validator = RecipeValidator(args.recipes, args.ingredients, args.categories)
        if not validator.validate():
            validator.print_report()
            validator.save_errors()
            print("Validation FAILED. Aborting import.")
            sys.exit(1)
        print("Validation passed!")

    importer = RecipeImporter(args.recipes, args.ingredients, args.categories, args.dry_run)
    await importer.run()

if __name__ == "__main__":
    asyncio.run(main())
