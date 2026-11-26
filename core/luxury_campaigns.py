from pathlib import Path
from urllib.parse import urlencode

from django.conf import settings
from django.templatetags.static import static
from django.urls import reverse

from PIL import Image

from products.demo_catalogue import PREVIEW_PHOTOS, PREVIEW_PRODUCTS
from products.models import Category, Product

from core.home_offers import homepage_offers


def campaign_image(filename):

    relative = (
        "fashion-library/banners/"
        + filename
    )

    path = Path(settings.MEDIA_ROOT) / relative

    if not path.is_file():
        return ""

    try:

        with Image.open(path) as image:

            if image.format not in {
                "JPEG", "PNG", "WEBP"
            }:
                return ""

            if image.width < 800:
                return ""

            if image.height < 500:
                return ""

            if image.width * image.height > 20_000_000:
                return ""

            image.verify()

    except (OSError, ValueError):
        return ""

    return (
        settings.MEDIA_URL.rstrip("/")
        + "/"
        + relative
    )


def preview_category_photos():
    products = Product.objects.filter(
        sku__in=[item['sku'] for item in PREVIEW_PRODUCTS],
        is_active=True,
        category__is_active=True,
    ).order_by('sku').values_list('sku', 'slug', 'category__slug', 'name')

    photos = {}
    for sku, slug, category, name in products:
        if asset := PREVIEW_PHOTOS.get((sku, slug)):
            photos.setdefault(category, {'url': static(asset), 'alt': name})
    return photos


def luxury_campaigns(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    shop_url = reverse("products:list")

    categories = set(
        Category.objects.filter(
            is_active=True
        ).values_list("slug", flat=True)
    )
    preview_photos = preview_category_photos()
    signature_photo = preview_photos.get('kurtis') or next(iter(preview_photos.values()), {})

    definitions = [

        {
            "label": "THE SIGNATURE COLLECTION",
            "title": "Elegance, Redefined.",
            "description": "Discover your next favourite look.",
            "arabic": "أناقة بلا حدود",
            "button": "Explore Collection",
            "image": "signature.jpg",
            "category": "",
            "theme": "signature",
        },

        {
            "label": "THE ETHNIC EDIT",
            "title": "Timeless Traditions.",
            "description": "Beautiful styles for every occasion.",
            "arabic": "",
            "button": "Discover Sarees",
            "image": "ethnic.jpg",
            "category": "sarees",
            "theme": "ethnic",
        },

        {
            "label": "EVERYDAY LUXURY",
            "title": "The Modern Woman.",
            "description": "Effortless fashion, everyday.",
            "arabic": "",
            "button": "Shop the Edit",
            "image": "modern.jpg",
            "category": "western-wear",
            "theme": "modern",
        },

        {
            "label": "THE FINISHING TOUCH",
            "title": "Little Luxuries.",
            "description": "Complete your look with beautiful details.",
            "arabic": "",
            "button": "Shop Jewellery",
            "image": "accessories.jpg",
            "category": "jewellery",
            "theme": "accessories",
        },

    ]

    campaigns = []

    for item in definitions:

        category = item["category"]

        if category and category not in categories:
            continue

        image = campaign_image(
            item["image"]
        )
        fallback = preview_photos.get(category, {}) if category else signature_photo

        url = shop_url

        if category:

            url += "?" + urlencode({
                "category": category
            })

        campaigns.append({
            **item,
            "image_url": image or fallback.get('url', ''),
            "image_alt": item['title'] if image else fallback.get('alt', ''),
            "url": url
        })

    offers = homepage_offers(request).get(
        "homepage_offers", []
    )

    return {
        "luxury_campaigns": campaigns,
        "luxury_campaign_offers": offers,
        "home_preview_photos": preview_photos,
    }
