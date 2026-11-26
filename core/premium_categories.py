from pathlib import Path
from urllib.parse import urlencode

from django.conf import settings
from django.db.models import Count, Q
from django.shortcuts import render
from django.urls import reverse
from django.templatetags.static import static

from PIL import Image

from products.models import Category, Product

from core.image_registry import (
    load_image_registry,
    is_approved_image
)


CATEGORY_ORDER = [
    "kurtis",
    "sarees",
    "salwar-suits",
    "western-wear",
    "co-ord-sets",
    "dresses",
    "handbags",
    "jewellery",
    "footwear",
    "beauty-and-makeup",
    "hair-accessories",
    "nightwear",
]


CATEGORY_LABELS = {
    "kurtis": "Kurtis",
    "sarees": "Sarees",
    "salwar-suits": "Ethnic Wear",
    "western-wear": "Western",
    "co-ord-sets": "Co-ords",
    "dresses": "Dresses",
    "handbags": "Bags",
    "jewellery": "Jewellery",
    "footwear": "Shoes",
    "beauty-and-makeup": "Beauty",
    "hair-accessories": "Accessories",
    "nightwear": "Nightwear",
}


def local_category_photo(slug):

    if slug not in CATEGORY_ORDER:
        return ""

    for extension in ("jpg", "jpeg", "png", "webp"):

        relative = (
            f"fashion-library/categories/"
            f"{slug}.{extension}"
        )

        path = Path(settings.MEDIA_ROOT) / relative

        if not path.is_file():
            continue

        try:

            with Image.open(path) as image:

                if image.format not in {
                    "JPEG", "PNG", "WEBP"
                }:
                    continue

                if min(image.size) < 400:
                    continue

                if image.width * image.height > 20_000_000:
                    continue

                image.verify()

            return (
                settings.MEDIA_URL.rstrip("/")
                + "/"
                + relative
            )

        except (
            OSError,
            ValueError,
            Image.DecompressionBombError
        ):
            continue

    return ""


def get_premium_categories():

    registry = load_image_registry()

    categories = Category.objects.filter(
        is_active=True
    ).annotate(
        product_count=Count(
            "products",
            filter=Q(products__is_active=True)
        )
    ).filter(
        product_count__gt=0
    )

    products = Product.objects.filter(
        is_active=True,
        category__is_active=True,
        pk__in=[
            int(key)
            for key in registry
            if key.isdigit()
        ]
    ).order_by(
        "-is_featured",
        "-created_at"
    )

    approved_photos = {}

    for product in products:

        if product.category_id in approved_photos:
            continue

        if is_approved_image(product, registry):

            approved_photos[
                product.category_id
            ] = product.image.url

    result = []

    shop = reverse("products:list")

    for category in categories:

        photo = (
            local_category_photo(category.slug)
            or approved_photos.get(category.pk, "")
        )

        illustration = (
            category.slug
            if category.slug in CATEGORY_ORDER
            else "default"
        )

        result.append({

            "name": category.name,

            "label": CATEGORY_LABELS.get(
                category.slug,
                category.name
            ),

            "slug": category.slug,

            "count": category.product_count,

            "image": photo or static(
                f"images/categories/{illustration}.svg"
            ),

            "has_photo": bool(photo),

            "url": shop + "?" + urlencode({
                "category": category.slug
            })

        })

    order = {
        slug: index
        for index, slug in enumerate(CATEGORY_ORDER)
    }

    result.sort(
        key=lambda item: (
            order.get(item["slug"], 999),
            item["name"]
        )
    )

    return result


def premium_category_context(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    return {
        "premium_visual_categories":
            get_premium_categories()
    }


def collection_directory(request):

    return render(
        request,
        "core/collections.html",
        {
            "collections": get_premium_categories()
        }
    )
