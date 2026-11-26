import os
import sys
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

products = Product.objects.filter(
    is_active=True,
    category__is_active=True
).select_related("category").order_by(
    "category__name",
    "name"
)

report = []

approved = 0

for product in products:

    verified = is_approved_image(
        product,
        registry
    )

    if verified:
        approved += 1

    report.append({

        "id": product.pk,

        "sku": product.sku,

        "name": product.name,

        "category": product.category.name,

        "category_slug": product.category.slug,

        "current_image": str(product.image),

        "approved": verified,

        "suggested_photo_description": (
            f"Professional luxury ecommerce "
            f"studio photograph of {product.name}, "
            f"accurate product colour and material, "
            f"neutral champagne background, "
            f"soft natural lighting, "
            f"premium fashion catalogue, "
            f"portrait 4:5 composition"
        )

    })

output = (
    ROOT
    / "docs/image_sourcing/fashion_catalogue.json"
)

output.write_text(
    json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    )
)

print("\nEZY PROFESSIONAL FASHION STUDIO")
print("=" * 50)
print("Active products:", len(report))
print("Approved photographs:", approved)
print("Photographs required:", len(report)-approved)
print("Catalogue:", output)
