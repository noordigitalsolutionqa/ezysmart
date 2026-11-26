import os
import sys
import json
import random
import hashlib
import argparse
import sqlite3

from pathlib import Path
from datetime import datetime
from io import BytesIO
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent

os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from django.core.files.base import ContentFile
from products.models import Product

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

LIBRARY = ROOT / "media/fashion_library"

CATEGORIES = {
    "Kurtis": "kurtis",
    "Sarees": "sarees",
    "Salwar Suits": "salwar-suits",
    "Co-ord Sets": "co-ord-sets",
    "Western Wear": "western-wear",
    "Nightwear": "nightwear",
    "Jewellery": "jewellery",
    "Handbags": "handbags",
    "Footwear": "footwear",
    "Hair Accessories": "hair-accessories",
    "Beauty and Makeup": "beauty",
    "Dresses": "dresses"
}

Image.MAX_IMAGE_PIXELS = 20_000_000

def optimize(path):

    with Image.open(path) as source:

        if source.format not in {"JPEG", "PNG", "WEBP"}:
            raise ValueError("Unsupported format")

        if source.width * source.height > 20_000_000:
            raise ValueError("Image too large")

        if min(source.size) < 400:
            raise ValueError("Resolution too low")

        image = ImageOps.exif_transpose(source)
        image = image.convert("RGB")

        image = ImageOps.fit(
            image,
            (800, 1000),
            method=Image.Resampling.LANCZOS
        )

        output = BytesIO()

        image.save(
            output,
            format="JPEG",
            quality=90,
            optimize=True
        )

        return output.getvalue()


if args.apply:

    backup = ROOT / "backups" / (
        "fashion-library-" +
        datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    )

    backup.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(ROOT / "db.sqlite3") as source:
        with sqlite3.connect(backup / "db.sqlite3") as target:
            source.backup(target)

    print("Database backup:", backup)


products = Product.objects.filter(
    sku__startswith="EZY-DEMO-",
    is_active=True
).select_related("category")

manifest = ROOT / "docs/image_sourcing/local_fashion.json"
manifest.parent.mkdir(parents=True, exist_ok=True)

records = (
    json.loads(manifest.read_text())
    if manifest.exists()
    else {}
)

pools = {}

for category, folder in CATEGORIES.items():

    directory = LIBRARY / folder

    if not directory.exists():
        continue

    pool = []

    for path in sorted(directory.iterdir()):

        if not path.is_file():
            continue

        try:
            data = optimize(path)
            pool.append((path, data))

        except Exception as error:
            print("SKIPPED:", path.name, error)

    random.shuffle(pool)
    pools[category] = pool

    print(category, "| Available:", len(pool))


updated = 0
missing = 0

for product in products:

    pool = pools.get(product.category.name, [])

    if not pool:
        missing += 1
        continue

    path, data = pool[product.pk % len(pool)]

    print("MATCH:", product.sku, "->", path.name)

    if not args.apply:
        continue

    digest = hashlib.sha256(data).hexdigest()

    previous = str(product.image)

    old = records.get(str(product.pk), {})

    if (
        old.get("sha256") == digest
        and old.get("new_image") == previous
        and product.image
        and product.image.storage.exists(previous)
    ):
        continue

    filename = f"curated/{product.pk}-{digest[:12]}.jpg"

    product.image.save(
        filename,
        ContentFile(data),
        save=False
    )

    product.save(update_fields=["image"])

    records[str(product.pk)] = {
        "sku": product.sku,
        "name": product.name,
        "category": product.category.name,
        "source": str(path.relative_to(ROOT)),
        "previous_image": previous,
        "new_image": str(product.image),
        "sha256": digest,
        "illustrative": True
    }

    temp = manifest.with_suffix(".tmp")

    temp.write_text(
        json.dumps(records, indent=2)
    )

    temp.replace(manifest)

    updated += 1

print("\nProducts updated:", updated)
print("Products without category images:", missing)
print("Mode:", "APPLY" if args.apply else "PREVIEW")
