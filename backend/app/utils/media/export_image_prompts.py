"""
Export image prompts for recipes without image_url to CSV.

Usage from backend/ directory:
    python -m app.utils.media.export_image_prompts --out prompts.csv --limit 200
"""

import argparse
import asyncio
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import AsyncSessionLocal
from app.models.recipe import Recipe, RecipeI18n


async def export_prompts(output_file: str, limit: int | None = None):
    """
    Export recipes without image_url to CSV with recipe_id, title_ru, image_prompt.
    """
    print(f"Exporting image prompts to {output_file}...")
    
    async with AsyncSessionLocal() as session:
        # Query recipes without image_url
        stmt = (
            select(Recipe)
            .where(Recipe.image_url.is_(None))
            .order_by(Recipe.id)
        )
        
        if limit:
            stmt = stmt.limit(limit)
        
        result = await session.execute(stmt)
        recipes = result.scalars().all()
        
        if not recipes:
            print("No recipes without image_url found.")
            return
        
        print(f"Found {len(recipes)} recipes without images.")
        
        # Get Russian titles for all recipes
        recipe_ids = [r.id for r in recipes]
        stmt_i18n = (
            select(RecipeI18n)
            .where(RecipeI18n.recipe_id.in_(recipe_ids), RecipeI18n.lang == 'ru')
        )
        result_i18n = await session.execute(stmt_i18n)
        i18n_map = {i18n.recipe_id: i18n.title for i18n in result_i18n.scalars()}
        
        # Write to CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['recipe_id', 'title_ru', 'image_prompt'])
            
            count = 0
            for recipe in recipes:
                title_ru = i18n_map.get(recipe.id, f"Recipe {recipe.id}")
                # image_prompt is assumed to be stored in recipe.image_url field temporarily
                # or we can generate a default prompt
                image_prompt = f"Food photography of {title_ru}, professional lighting, appetizing, high quality"
                writer.writerow([recipe.id, title_ru, image_prompt])
                count += 1
            
            print(f"Exported {count} prompts to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Export image prompts for recipes")
    parser.add_argument("--out", required=True, help="Output CSV file path")
    parser.add_argument("--limit", type=int, help="Limit number of recipes to export")
    args = parser.parse_args()
    
    asyncio.run(export_prompts(args.out, args.limit))


if __name__ == "__main__":
    main()
