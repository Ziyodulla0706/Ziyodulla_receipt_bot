"""
Import image URLs from CSV and update recipes.

Usage from backend/ directory:
    python -m app.utils.media.import_image_urls --in image_urls.csv --dry-run
    python -m app.utils.media.import_image_urls --in image_urls.csv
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
from app.models.recipe import Recipe


async def import_urls(input_file: str, dry_run: bool = False):
    """
    Import image URLs from CSV and update recipes.image_url.
    CSV format: recipe_id,image_url
    """
    print(f"Reading image URLs from {input_file}...")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} not found.")
        sys.exit(1)
    
    updates = []
    with open(input_file, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                recipe_id = int(row['recipe_id'])
                image_url = row['image_url'].strip()
                if not image_url:
                    print(f"Warning: Empty image_url for recipe_id={recipe_id}, skipping.")
                    continue
                updates.append((recipe_id, image_url))
            except (ValueError, KeyError) as e:
                print(f"Warning: Invalid row {row}, error: {e}")
                continue
    
    if not updates:
        print("No valid updates found in CSV.")
        return
    
    print(f"Found {len(updates)} image URLs to import.")
    
    async with AsyncSessionLocal() as session:
        updated_count = 0
        not_found_count = 0
        
        for recipe_id, image_url in updates:
            stmt = select(Recipe).where(Recipe.id == recipe_id)
            result = await session.execute(stmt)
            recipe = result.scalar_one_or_none()
            
            if not recipe:
                print(f"Warning: Recipe with id={recipe_id} not found, skipping.")
                not_found_count += 1
                continue
            
            if dry_run:
                print(f"[DRY RUN] Would update recipe_id={recipe_id} with image_url={image_url}")
            else:
                recipe.image_url = image_url
                updated_count += 1
        
        if not dry_run:
            await session.commit()
            print(f"Successfully updated {updated_count} recipes.")
        else:
            print(f"[DRY RUN] Would update {len(updates) - not_found_count} recipes.")
        
        if not_found_count > 0:
            print(f"Warning: {not_found_count} recipes not found in database.")


def main():
    parser = argparse.ArgumentParser(description="Import image URLs for recipes")
    parser.add_argument("--in", dest="input_file", required=True, help="Input CSV file path")
    parser.add_argument("--dry-run", action="store_true", help="Dry run mode (no changes)")
    args = parser.parse_args()
    
    asyncio.run(import_urls(args.input_file, args.dry_run))


if __name__ == "__main__":
    main()
