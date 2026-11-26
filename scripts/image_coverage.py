import os
import sys
import json

from pathlib import Path
from collections import defaultdict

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

summary = defaultdict(
    lambda: {
        "total": 0,
        "available": 0,
        "missing": 0,
        "approved": 0
    }
)

missing = []

products = Product.objects.filter(
    is_active=True,
    category__is_active=True
).select_related("category")

for product in products:

    category = summary[product.category.name]

    category["total"] += 1

    exists = bool(
        product.image
        and product.image.storage.exists(
            product.image.name
        )
    )

    if exists:

        category["available"] += 1

    else:

        category["missing"] += 1

        missing.append({
            "sku": product.sku,
            "name": product.name,
            "category": product.category.name
        })

    if is_approved_image(product, registry):

        category["approved"] += 1

print("\nEZY SMART SHOP IMAGE COVERAGE")
print("=" * 65)

for name, data in sorted(summary.items()):

    print(
        name,
        "| Total:", data["total"],
        "| Available:", data["available"],
        "| Missing:", data["missing"],
        "| Approved:", data["approved"]
    )

totals = {
    key: sum(item[key] for item in summary.values())
    for key in [
        "total",
        "available",
        "missing",
        "approved"
    ]
}

coverage = (
    totals["approved"] / totals["total"] * 100
    if totals["total"] else 0
)

print("\nTOTAL:", totals)
print("Approved image coverage:", round(coverage, 2), "%")

output = ROOT / "docs/image_sourcing/coverage.json"

output.write_text(
    json.dumps({
        "categories": dict(summary),
        "totals": totals,
        "approved_coverage": coverage,
        "missing_products": missing
    }, indent=2, ensure_ascii=False)
)

print("Report saved:", output)
