from urllib.parse import urlsplit

from django.shortcuts import render
from products.models import Product

from .image_registry import (
    load_image_registry,
    is_approved_image
)


def safe_url(value):

    if not isinstance(value, str):
        return ""

    try:

        parsed = urlsplit(value)

        if parsed.scheme in {"http", "https"} and parsed.hostname:
            return value

    except ValueError:

        pass

    return ""


def image_credits(request):

    registry = load_image_registry()

    products = Product.objects.filter(
        is_active=True,
        category__is_active=True,
        pk__in=[
            int(key)
            for key in registry
            if key.isdigit()
        ]
    ).order_by("name")

    credits = []

    for product in products:

        if not is_approved_image(product, registry):
            continue

        record = registry[str(product.pk)]

        credits.append({

            "product": product,
            "title": record.get("title"),
            "creator": record.get("creator"),
            "license": record.get("license"),
            "license_url": safe_url(
                record.get("license_url")
            ),
            "source_page": safe_url(
                record.get("source_page")
            ),
            "modifications": record.get(
                "modifications"
            )

        })

    return render(
        request,
        "core/image_credits.html",
        {"credits": credits}
    )
