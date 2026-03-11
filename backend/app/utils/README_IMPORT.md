# Recipe Import Utilities

These utilities allow you to validate and import recipes from JSON files into the PostgreSQL database.

## Preparation

Ensure you have your JSON files ready:
- `categories.json`
- `ingredients_canonical.json`
- `recipes_batch_01.json` (and others)

## 1. Validation

Before importing, it's highly recommended to validate your data. This script checks for format, uniqueness, ranges, and existence of related data (categories, ingredients).

```bash
python -m app.utils.importer.validate_recipes_json \
  --recipes path/to/recipes_batch_01.json \
  --ingredients path/to/ingredients_canonical.json \
  --categories path/to/categories.json \
  --expect-count 100
```

### Outputs:
- **Console**: Summary of errors and first 30 detailed errors.
- **`validation_errors.json`**: Full list of all validation errors.

## 2. Import

The import script will upsert categories and ingredients, then import recipes. It is idempotent:
- Categories are matched by `key`.
- Ingredients are matched by `external_id`.
- Recipes are skipped if a recipe with the same `title_ru` already exists in the database.

```bash
python -m app.utils.importer.import_recipes_json \
  --recipes path/to/recipes_batch_01.json \
  --ingredients path/to/ingredients_canonical.json \
  --categories path/to/categories.json
```

### Options:
- `--dry-run`: Performs the whole import process but rolls back changes at the end. Generates the report.
- `--skip-validation`: Skips the initial validation step (not recommended).

### Outputs:
- **`logs/import/import_log_YYYYMMDD_HHMMSS.jsonl`**: Detailed logs of the import process.
- **`report_import.md`**: Markdown report with summary of added/updated items and skipped recipes.

## Import Order
1. Always run `validate_recipes_json.py` first to ensure data integrity.
2. Run `import_recipes_json.py` with `--dry-run` to see the report.
3. Finally, run `import_recipes_json.py` without `--dry-run` to apply changes.
