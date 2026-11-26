#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

mkdir -p scripts
mkdir -p docs/image_sourcing
mkdir -p media/products/verified
mkdir -p "$HOME/ezy-fashion-import"

cat > scripts/import_fashion_photos.py <<'PY'
import os
import sys
import json
import uuid
import hashlib
import argparse

from pathlib import Path
from io import BytesIO
from datetime import datetime, timezone

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from django.core.files.base import ContentFile
from django.db import transaction
from products.models import Product

parser = argparse.ArgumentParser()

parser.add_argument(
    "--folder",
    default=str(
        Path.home() / "ezy-fashion-import"
    )
)

parser.add_argument(
    "--apply",
    action="store_true"
)

args = parser.parse_args()

folder = Path(args.folder).expanduser()

folder.mkdir(
    parents=True,
    exist_ok=True
)

manifest = (
    ROOT
    / "docs/image_sourcing/applied.json"
)

registry = (
    json.loads(manifest.read_text())
    if manifest.exists()
    else {}
)

rights_file = folder / "rights.json"

rights = (
    json.loads(rights_file.read_text())
    if rights_file.exists()
    else {}
)

Image.MAX_IMAGE_PIXELS = 20_000_000

allowed = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

files = sorted(
    path for path in folder.iterdir()
    if path.is_file()
    and path.suffix.lower() in allowed
)

success = 0
failed = 0
previewed = 0

print("\nEZY FASHION PHOTO IMPORTER")
print("=" * 55)

for path in files:

    try:

        sku = path.stem.upper()

        product = Product.objects.get(
            sku=sku
        )

        permission = rights.get(
            path.name, {}
        )

        if permission.get(
            "confirmed"
        ) is not True:

            raise ValueError(
                "Image usage permission not confirmed."
            )

        licence = permission.get(
            "license", ""
        )

        if licence not in {
            "owned",
            "supplier-permission",
            "cc0",
            "pdm",
            "by"
        }:

            raise ValueError(
                "Unsupported image licence."
            )

        if licence == "by" and not all(
            permission.get(key)
            for key in (
                "creator",
                "source_page",
                "license_url"
            )
        ):

            raise ValueError(
                "Attribution details missing."
            )

        if path.stat().st_size > (
            20 * 1024 * 1024
        ):

            raise ValueError(
                "Image exceeds 20 MB."
            )

        with Image.open(path) as source:

            if source.format not in {
                "JPEG", "PNG", "WEBP"
            }:

                raise ValueError(
                    "Unsupported image format."
                )

            if (
                source.width * source.height
                > 20_000_000
            ):

                raise ValueError(
                    "Image dimensions too large."
                )

            if min(source.size) < 500:

                raise ValueError(
                    "Image resolution below 500 pixels."
                )

            image = ImageOps.exif_transpose(
                source
            ).convert("RGBA")

            image.thumbnail(
                (1000, 1250),
                Image.Resampling.LANCZOS
            )

            canvas = Image.new(
                "RGB",
                (1000, 1250),
                "#F7F3EF"
            )

            canvas.paste(
                image,
                (
                    (1000-image.width)//2,
                    (1250-image.height)//2
                ),
                image
            )

            buffer = BytesIO()

            canvas.save(
                buffer,
                format="JPEG",
                quality=90,
                optimize=True
            )

        data = buffer.getvalue()

        digest = hashlib.sha256(
            data
        ).hexdigest()

        key = str(product.pk)

        existing = registry.get(key, {})

        if (
            existing.get("sha256") == digest
            and existing.get("new_image")
                == str(product.image)
            and product.image
            and product.image.storage.exists(
                product.image.name
            )
        ):

            print("SKIP:", sku, "Already imported")
            continue

        duplicate = any(
            item.get("sha256") == digest
            for other, item in registry.items()
            if other != key
        )

        if duplicate:

            raise ValueError(
                "Duplicate photograph requires review."
            )

        print("\nPRODUCT:", product.name)
        print("SKU:", sku)
        print("IMAGE:", path.name)
        print("SIZE:", len(data), "bytes")

        if not args.apply:

            previewed += 1
            print("PREVIEW: Ready to import")
            continue

        previous = str(product.image)

        filename = (
            f"verified/{sku.lower()}-"
            f"{uuid.uuid4().hex[:10]}.jpg"
        )

        if manifest.exists():

            backup = manifest.with_name(
                "applied-backup-"
                + datetime.now().strftime(
                    "%Y%m%d-%H%M%S-%f"
                )
                + ".json"
            )

            backup.write_bytes(
                manifest.read_bytes()
            )

        with transaction.atomic():

            locked = Product.objects.select_for_update().get(
                pk=product.pk
            )

            if str(locked.image) != previous:

                raise ValueError(
                    "Product image changed during import."
                )

            locked.image.save(
                filename,
                ContentFile(data),
                save=False
            )

            locked.save(
                update_fields=["image"]
            )

            new_record = {
                "sku": locked.sku,
                "name": locked.name,
                "previous_image": previous,
                "new_image": str(locked.image),
                "title": path.name,
                "creator": permission.get("creator"),
                "license": licence,
                "license_url": permission.get(
                    "license_url"
                ),
                "source_page": permission.get(
                    "source_page"
                ),
                "modifications": (
                    "Resized, padded and compressed"
                ),
                "sha256": digest,
                "applied_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

        registry[key] = new_record

        temporary = manifest.with_suffix(
            ".tmp"
        )

        temporary.write_text(
            json.dumps(
                registry,
                indent=2,
                ensure_ascii=False
            )
        )

        temporary.replace(manifest)

        success += 1

        print("SUCCESS:", locked.image.name)

    except Exception as error:

        failed += 1

        print(
            "FAILED:",
            path.name,
            "|",
            error
        )

print("\n" + "=" * 55)
print("Images found:", len(files))
print("Ready for import:", previewed)
print("Imported:", success)
print("Failed:", failed)
print("Mode:", "APPLY" if args.apply else "PREVIEW")
PY

cat > scripts/export_photo_requirements.py <<'PY'
import os
import sys
import csv
import json

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from products.models import Product
from core.image_registry import (
    load_image_registry,
    is_approved_image
)

registry = load_image_registry()

folder = Path.home() / "ezy-fashion-import"

folder.mkdir(
    parents=True,
    exist_ok=True
)

output = folder / "photo-requirements.csv"

rights = {}

count = 0

with output.open(
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "SKU",
        "Product",
        "Category",
        "Required filename"
    ])

    for product in Product.objects.filter(
        is_active=True,
        category__is_active=True
    ).select_related(
        "category"
    ).order_by(
        "category__name",
        "name"
    ):

        if is_approved_image(
            product,
            registry
        ):

            continue

        filename = product.sku + ".jpg"

        writer.writerow([
            product.sku,
            product.name,
            product.category.name,
            filename
        ])

        rights[filename] = {
            "confirmed": False,
            "license": "",
            "creator": "",
            "source_page": "",
            "license_url": ""
        }

        count += 1

rights_file = folder / "rights-template.json"

rights_file.write_text(
    json.dumps(
        rights,
        indent=2,
        ensure_ascii=False
    )
)

print("\nPHOTO REQUIREMENTS")
print("=" * 50)
print("Photographs required:", count)
print("Product list:", output)
print("Permission template:", rights_file)
PY

python scripts/export_photo_requirements.py

python scripts/import_fashion_photos.py

python manage.py check

python manage.py collectstatic --noinput

echo ""
echo "========================================"
echo " EZY PROFESSIONAL PHOTO IMPORTER"
echo " INSTALLATION COMPLETED"
echo "========================================"
echo ""
echo "Import folder:"
echo "$HOME/ezy-fashion-import"
echo ""
echo "Existing product photographs preserved."
echo "Product photography requirements exported."
echo ""

