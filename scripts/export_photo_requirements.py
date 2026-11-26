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
