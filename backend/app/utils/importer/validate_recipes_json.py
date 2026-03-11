import json
import argparse
import sys
import os
from typing import List, Dict, Any, Optional
from .helpers import load_json, save_json, is_cyrillic, WHITELIST_TAGS, WHITELIST_UNITS

class RecipeValidator:
    def __init__(self, recipes_path: str, ingredients_path: str, categories_path: str, expect_count: Optional[int] = None):
        self.recipes_path = recipes_path
        self.ingredients_path = ingredients_path
        self.categories_path = categories_path
        self.expect_count = expect_count
        self.errors = []
        self.recipes = []
        self.valid_categories = set()
        self.valid_ingredients = set()

    def validate(self) -> bool:
        try:
            self.recipes = load_json(self.recipes_path)
            categories_data = load_json(self.categories_path)
            ingredients_data = load_json(self.ingredients_path)
            
            self.valid_categories = {c['key'] for c in categories_data}
            self.valid_ingredients = {i['id'] for i in ingredients_data}
        except Exception as e:
            self.add_error("file_load", str(e))
            return False

        if not isinstance(self.recipes, list):
            self.add_error("json_type", "Recipes JSON must be a list of objects")
            return False

        if self.expect_count is not None and len(self.recipes) != self.expect_count:
            self.add_error("count_mismatch", f"Expected {self.expect_count} recipes, found {len(self.recipes)}")

        seen_titles_ru = set()

        for idx, recipe in enumerate(self.recipes):
            self._validate_recipe(idx, recipe, seen_titles_ru)

        return len(self.errors) == 0

    def add_error(self, code: str, message: str, path: str = "", recipe_index: Optional[int] = None, title_ru: str = ""):
        self.errors.append({
            "code": code,
            "message": message,
            "path": path,
            "recipe_index": recipe_index,
            "title_ru": title_ru
        })

    def _validate_recipe(self, idx: int, recipe: Dict[str, Any], seen_titles_ru: set):
        title_ru = recipe.get("title_ru", f"unnamed_{idx}")
        prefix = f"recipes[{idx}]"

        # 3) category_key
        cat_key = recipe.get("category_key")
        if cat_key not in self.valid_categories:
            self.add_error("invalid_category", f"Category key '{cat_key}' not found", f"{prefix}.category_key", idx, title_ru)

        # 4) titles
        if not recipe.get("title_ru"):
            self.add_error("missing_title_ru", "title_ru is empty", f"{prefix}.title_ru", idx, title_ru)
        else:
            t_ru_lower = recipe["title_ru"].lower()
            if t_ru_lower in seen_titles_ru:
                self.add_error("duplicate_title_ru", f"Duplicate title_ru: {recipe['title_ru']}", f"{prefix}.title_ru", idx, title_ru)
            seen_titles_ru.add(t_ru_lower)

        title_uz = recipe.get("title_uz", "")
        if not title_uz:
            self.add_error("missing_title_uz", "title_uz is empty", f"{prefix}.title_uz", idx, title_ru)
        elif is_cyrillic(title_uz):
            self.add_error("cyrillic_in_uz", "title_uz contains Cyrillic characters", f"{prefix}.title_uz", idx, title_ru)

        # 5) times and fields
        ranges = {
            "prep_time_min": (1, 240),
            "cook_time_min": (1, 360),
            "difficulty": (1, 5),
            "servings_default": (1, 12)
        }
        for field, (min_v, max_v) in ranges.items():
            val = recipe.get(field)
            if val is None or not (min_v <= val <= max_v):
                self.add_error("out_of_range", f"{field} must be between {min_v} and {max_v}", f"{prefix}.{field}", idx, title_ru)

        # 6) tags
        tags = recipe.get("tags", [])
        for t_idx, tag in enumerate(tags):
            if tag not in WHITELIST_TAGS:
                self.add_error("invalid_tag", f"Tag '{tag}' is not in whitelist", f"{prefix}.tags[{t_idx}]", idx, title_ru)

        # 7) ingredients
        ingredients = recipe.get("ingredients", [])
        if not (3 <= len(ingredients) <= 20):
            self.add_error("ingredients_count", f"Ingredients count must be 3..20, got {len(ingredients)}", f"{prefix}.ingredients", idx, title_ru)
        
        for i_idx, ing in enumerate(ingredients):
            i_prefix = f"{prefix}.ingredients[{i_idx}]"
            ing_id = ing.get("ingredient_id")
            if ing_id not in self.valid_ingredients:
                self.add_error("invalid_ingredient_id", f"Ingredient ID {ing_id} not found", f"{i_prefix}.ingredient_id", idx, title_ru)
            
            unit = ing.get("unit")
            if unit not in WHITELIST_UNITS:
                self.add_error("invalid_unit", f"Unit '{unit}' not allowed", f"{i_prefix}.unit", idx, title_ru)
            
            qty = ing.get("qty")
            note_ru = ing.get("note_ru", "")
            note_uz = ing.get("note_uz", "")
            
            if qty is None:
                if note_ru != "по вкусу":
                    self.add_error("invalid_qty_null", "If qty is null, note_ru must be 'по вкусу'", f"{i_prefix}.note_ru", idx, title_ru)
                if not ("ta" in note_uz or "ko‘ra" in note_uz or "ko'ra" in note_uz):
                    self.add_error("invalid_qty_null_uz", "If qty is null, note_uz must contain 'ta' or 'ko‘ra'", f"{i_prefix}.note_uz", idx, title_ru)
            else:
                if not (isinstance(qty, (int, float)) and qty > 0):
                    self.add_error("invalid_qty_value", "qty must be a number > 0", f"{i_prefix}.qty", idx, title_ru)

        # 8) steps
        for lang in ['ru', 'uz']:
            steps = recipe.get(f"steps_{lang}", [])
            if not (4 <= len(steps) <= 12):
                self.add_error("steps_count", f"Steps {lang} count must be 4..12, got {len(steps)}", f"{prefix}.steps_{lang}", idx, title_ru)
            
            if lang == 'uz':
                for s_idx, step in enumerate(steps):
                    if is_cyrillic(step):
                        self.add_error("cyrillic_in_steps_uz", f"Steps uz [{s_idx}] contains Cyrillic", f"{prefix}.steps_uz[{s_idx}]", idx, title_ru)

    def print_report(self):
        if not self.errors:
            print("OK: Validation passed!")
            return

        print(f"FAIL: Found {len(self.errors)} errors")
        for error in self.errors[:30]:
            print(f"- {error['path']}: {error['message']} (Recipe: {error['title_ru']})")
        
        if len(self.errors) > 30:
            print(f"... and {len(self.errors) - 30} more errors")

    def save_errors(self):
        save_json("validation_errors.json", self.errors)
        print(f"Full error report saved to validation_errors.json")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recipes", required=True)
    parser.add_argument("--ingredients", required=True)
    parser.add_argument("--categories", required=True)
    parser.add_argument("--expect-count", type=int)
    args = parser.parse_args()

    validator = RecipeValidator(args.recipes, args.ingredients, args.categories, args.expect_count)
    if validator.validate():
        validator.print_report()
        sys.exit(0)
    else:
        validator.print_report()
        validator.save_errors()
        sys.exit(1)

if __name__ == "__main__":
    main()
