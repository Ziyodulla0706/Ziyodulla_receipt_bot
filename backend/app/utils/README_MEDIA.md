# Media Pipeline for Recipe Images

This guide explains how to manage recipe images for your platform.

---

## Overview

The media pipeline consists of three main steps:
1. **Export** image prompts for recipes without images.
2. **Generate** images using AI tools (manually or via API).
3. **Import** image URLs back into the database.

---

## Prerequisites

- Python environment with project dependencies installed.
- Access to the database (set `DATABASE_URL` in `.env`).
- (Optional) Cloudinary account for image hosting.

---

## Step 1: Export Image Prompts

Export a CSV file containing recipes that need images:

```bash
python -m app.utils.media.export_image_prompts --out prompts.csv --limit 200
```

**Options:**
- `--out`: Output CSV file path (required).
- `--limit`: Limit the number of recipes to export (optional).

**Output format (`prompts.csv`):**
```
recipe_id,title_ru,image_prompt
1,Пышные блины,"Food photography of Пышные блины, professional lighting, appetizing, high quality"
2,Борщ классический,"Food photography of Борщ классический, professional lighting, appetizing, high quality"
```

---

## Step 2: Generate Images

Use the exported prompts to generate images with your preferred AI tool:
- **DALL-E** (OpenAI)
- **Midjourney**
- **Stable Diffusion**
- Any other image generation service

**Tips:**
- Save images with filenames matching the `recipe_id` (e.g., `1.jpg`, `2.png`).
- Use high-quality settings for best results.
- Recommended resolution: 1024x1024 or higher.

---

## Step 3: Upload Images to Cloud Storage

### Option A: Manual Upload

1. Upload images to your preferred hosting service (Cloudinary, S3, etc.).
2. Create a CSV file (`image_urls.csv`) with the following format:

```
recipe_id,image_url
1,https://res.cloudinary.com/yourcloud/image/upload/v1234567890/recipes/recipe_1.jpg
2,https://res.cloudinary.com/yourcloud/image/upload/v1234567890/recipes/recipe_2.jpg
```

### Option B: Automated Upload with Cloudinary (Optional)

If you have a Cloudinary account:

1. Install the Cloudinary SDK:
   ```bash
   pip install cloudinary
   ```

2. Set your Cloudinary URL:
   ```bash
   export CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME
   ```

3. Place all generated images in a folder (e.g., `images/`), named as `{recipe_id}.jpg` or `{recipe_id}.png`.

4. Run the upload script:
   ```bash
   python -m app.utils.media.cloudinary_upload --images-dir images/ --out image_urls.csv
   ```

The script will upload all images to Cloudinary and generate `image_urls.csv` automatically.

---

## Step 4: Import Image URLs to Database

Once you have `image_urls.csv`, import the URLs into the database:

```bash
# Dry run first to verify
python -m app.utils.media.import_image_urls --in image_urls.csv --dry-run

# Actual import
python -m app.utils.media.import_image_urls --in image_urls.csv
```

**Options:**
- `--in`: Input CSV file path (required).
- `--dry-run`: Preview changes without updating the database.

---

## Complete Workflow Example

```bash
# 1. Export prompts for recipes without images
python -m app.utils.media.export_image_prompts --out prompts.csv --limit 100

# 2. Generate images using AI (manual step)

# 3. Upload images to Cloudinary
export CLOUDINARY_URL=cloudinary://your_key:your_secret@your_cloud
python -m app.utils.media.cloudinary_upload --images-dir images/ --out image_urls.csv

# 4. Import URLs to database
python -m app.utils.media.import_image_urls --in image_urls.csv --dry-run
python -m app.utils.media.import_image_urls --in image_urls.csv
```

---

## Troubleshooting

### No recipes found
- Ensure there are recipes in the database with `image_url = NULL`.

### Cloudinary upload fails
- Verify `CLOUDINARY_URL` is set correctly.
- Check your Cloudinary account quota.

### Database connection error
- Verify `DATABASE_URL` in `.env` is correct.
- Ensure the database is running and accessible.

---

## Notes

- The `cloudinary_upload.py` script is optional. You can use any hosting service and manually create `image_urls.csv`.
- Image filenames must match `recipe_id` for automatic processing.
- Always run `--dry-run` first to verify your CSV data before importing.
