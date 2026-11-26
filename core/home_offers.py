import json

from pathlib import Path
from decimal import Decimal

from django.conf import settings
from django.db.models import F

from products.models import Product


def homepage_offers(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    manifest = (
        Path(settings.BASE_DIR)
        / "docs/image_sourcing/applied.json"
    )

    if not manifest.exists():
        return {"homepage_offers": []}

    try:

        approved = json.loads(
            manifest.read_text()
        )

    except (OSError, ValueError):

        return {"homepage_offers": []}

    ids = [
        int(key)
        for key in approved
        if key.isdigit()
    ]

    products = Product.objects.filter(
        pk__in=ids,
        is_active=True,
        category__is_active=True,
        stock__gt=0,
        price__gt=0,
        mrp__gt=F("price"),
        variants__isnull=True
    ).exclude(
        image=""
    ).select_related("category")

    offers = []

    for product in products:

        record = approved[str(product.pk)]

        if record.get("new_image") != str(product.image):
            continue

        if record.get("name") != product.name:
            continue

        if not product.image.storage.exists(
            product.image.name
        ):
            continue

        discount = int(
            (product.mrp - product.price)
            / product.mrp
            * Decimal("100")
        )

        if discount < 1:
            continue

        offers.append({
            "product": product,
            "discount": discount,
            "savings": product.mrp - product.price
        })

    offers.sort(
        key=lambda item: item["discount"],
        reverse=True
    )

    selected = []
    categories = set()

    for offer in offers:

        category = offer["product"].category_id

        if category in categories:
            continue

        selected.append(offer)
        categories.add(category)

        if len(selected) == 5:
            break

    return {
        "homepage_offers": selected
    }
