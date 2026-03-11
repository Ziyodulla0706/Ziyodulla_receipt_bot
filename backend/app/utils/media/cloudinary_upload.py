"""
Optional script to upload images to Cloudinary and generate image_urls.csv.

Prerequisites:
- pip install cloudinary
- Set CLOUDINARY_URL environment variable

Usage from backend/ directory:
    python -m app.utils.media.cloudinary_upload --images-dir images/ --out image_urls.csv
"""

import argparse
import csv
import os
import sys
from pathlib import Path

try:
    import cloudinary
    import cloudinary.uploader
    CLOUDINARY_AVAILABLE = True
except ImportError:
    CLOUDINARY_AVAILABLE = False


def upload_images(images_dir: str, output_csv: str):
    """
    Upload images from a directory to Cloudinary and generate image_urls.csv.
    Expects filenames in format: {recipe_id}.jpg or {recipe_id}.png
    """
    if not CLOUDINARY_AVAILABLE:
        print("Error: cloudinary library not installed.")
        print("Install with: pip install cloudinary")
        sys.exit(1)
    
    cloudinary_url = os.environ.get("CLOUDINARY_URL")
    if not cloudinary_url:
        print("Error: CLOUDINARY_URL environment variable not set.")
        print("Get your URL from Cloudinary dashboard and set it like:")
        print("export CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME")
        sys.exit(1)
    
    # Configure cloudinary from environment variable
    cloudinary.config(cloudinary_url=cloudinary_url)
    
    images_path = Path(images_dir)
    if not images_path.exists():
        print(f"Error: Directory {images_dir} not found.")
        sys.exit(1)
    
    # Find all image files
    image_files = list(images_path.glob("*.jpg")) + list(images_path.glob("*.png")) + list(images_path.glob("*.jpeg"))
    
    if not image_files:
        print(f"No image files found in {images_dir}")
        sys.exit(1)
    
    print(f"Found {len(image_files)} images to upload.")
    
    results = []
    for image_file in image_files:
        # Extract recipe_id from filename (e.g., 123.jpg -> 123)
        try:
            recipe_id = int(image_file.stem)
        except ValueError:
            print(f"Warning: Skipping {image_file.name} - filename is not a valid recipe_id")
            continue
        
        print(f"Uploading {image_file.name} for recipe_id={recipe_id}...")
        
        try:
            # Upload to cloudinary with public_id as recipe_{id}
            response = cloudinary.uploader.upload(
                str(image_file),
                public_id=f"recipe_{recipe_id}",
                folder="recipes",
                overwrite=True,
                resource_type="image"
            )
            
            image_url = response.get("secure_url")
            if image_url:
                results.append((recipe_id, image_url))
                print(f"  ✓ Uploaded: {image_url}")
            else:
                print(f"  ✗ Upload failed for {image_file.name}")
        except Exception as e:
            print(f"  ✗ Error uploading {image_file.name}: {e}")
    
    if not results:
        print("No images were successfully uploaded.")
        return
    
    # Write results to CSV
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['recipe_id', 'image_url'])
        for recipe_id, image_url in results:
            writer.writerow([recipe_id, image_url])
    
    print(f"\nSuccessfully uploaded {len(results)} images.")
    print(f"Image URLs written to {output_csv}")
    print(f"\nNext step: Import URLs to database with:")
    print(f"  python -m app.utils.media.import_image_urls --in {output_csv}")


def main():
    parser = argparse.ArgumentParser(description="Upload images to Cloudinary")
    parser.add_argument("--images-dir", required=True, help="Directory containing images")
    parser.add_argument("--out", required=True, help="Output CSV file path")
    args = parser.parse_args()
    
    upload_images(args.images_dir, args.out)


if __name__ == "__main__":
    main()
