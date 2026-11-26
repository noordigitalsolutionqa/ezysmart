import os
import sys
import random
import json
import time
from pathlib import Path
from io import BytesIO
from decimal import Decimal

import requests
from PIL import Image

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from django.core.files.base import ContentFile
from django.utils.text import slugify
from products.models import Category, Product

random.seed(42)

CATALOGUE = [
    ("Kurtis", [
        "Floral Cotton Kurti",
        "Anarkali Kurti",
        "A-Line Cotton Kurti",
        "Ajrakh Print Kurti",
        "Embroidered Kurti",
    ], 20, 299, 1499),

    ("Sarees", [
        "Kerala Kasavu Saree",
        "Mulmul Cotton Saree",
        "Organza Floral Saree",
        "Chanderi Saree",
        "Traditional Cotton Saree",
    ], 15, 499, 2499),

    ("Salwar Suits", [
        "Cotton Salwar Suit",
        "Embroidered Churidar Set",
        "Printed Salwar Set",
        "Festive Anarkali Set",
        "Straight Cut Suit",
    ], 10, 599, 1999),

    ("Co-ord Sets", [
        "Cotton Co-ord Set",
        "Floral Co-ord Set",
        "Linen Co-ord Set",
        "Printed Kurta Pant Set",
        "Casual Matching Set",
    ], 10, 499, 1499),

    ("Western Wear", [
        "Floral Maxi Dress",
        "Casual Midi Dress",
        "Women's Oversized Shirt",
        "High Waist Palazzo",
        "Casual Crop Top",
    ], 10, 399, 1299),

    ("Nightwear", [
        "Cotton Nighty",
        "Printed Nightdress",
        "Women's Pyjama Set",
        "Cotton Lounge Set",
        "Floral Nightwear",
    ], 10, 299, 899),

    ("Jewellery", [
        "Traditional Jhumka Earrings",
        "Antique Finish Necklace",
        "Palakka Style Necklace",
        "Kasu Mala Style Necklace",
        "Oxidised Silver Earrings",
        "Pearl Drop Earrings",
        "Temple Style Jewellery",
        "Chandbali Earrings",
        "Fashion Bangles",
        "Beaded Bracelet",
    ], 25, 99, 999),

    ("Handbags", [
        "Women's Tote Bag",
        "Casual Sling Bag",
        "Mini Shoulder Bag",
        "Quilted Handbag",
        "Women's Wallet",
    ], 15, 299, 1499),

    ("Hair Accessories", [
        "Satin Scrunchie",
        "Butterfly Hair Clip",
        "Pearl Hair Clip",
        "Fashion Claw Clip",
        "Decorative Hair Band",
    ], 15, 49, 399),

    ("Footwear", [
        "Women's Flat Sandals",
        "Embellished Sandals",
        "Women's Casual Flats",
        "Ethnic Jutti",
        "Women's Block Heels",
    ], 10, 299, 999),

    ("Beauty and Makeup", [
        "Matte Lipstick",
        "Makeup Brush Set",
        "Compact Powder",
        "Beauty Makeup Sponge",
        "Nail Polish",
    ], 10, 99, 799),
]

COLORS = [
    "Rose Pink",
    "Ivory",
    "Maroon",
    "Black",
    "Lavender",
    "Emerald Green",
    "Beige",
    "Mustard",
    "Navy Blue",
    "Pastel Pink",
]

session = requests.Session()
session.headers.update({
    "User-Agent": "EzySmartShop-DemoCatalogue/1.0"
})

image_cache = {}

def get_images(query):
    if query in image_cache:
        return image_cache[query]

    try:
        response = session.get(
            "https://api.openverse.org/v1/images/",
            params={
                "q": query,
                "page_size": 15,
                "license": "cc0,pdm",
                "mature": "false",
            },
            timeout=30,
        )

        response.raise_for_status()

        results = response.json().get(
            "results", []
        )

        results = [
            item for item in results
            if item.get("license") in ("cc0", "pdm")
        ]

        image_cache[query] = results
        time.sleep(2)

        return results

    except Exception as error:
        print("Image search error:", error)
        image_cache[query] = []
        return []


def download_image(product, query, index):
    results = get_images(query)

    if not results:
        return None

    ordered = results[index % len(results):]
    ordered += results[:index % len(results)]

    for item in ordered[:3]:
        url = item.get("url")

        if not url:
            continue

        try:
            response = session.get(
                url,
                timeout=25,
                stream=True
            )

            response.raise_for_status()

            data = bytearray()

            for chunk in response.iter_content(65536):
                data.extend(chunk)
                if len(data) > 10 * 1024 * 1024:
                    raise ValueError("Image too large")

            image = Image.open(
                BytesIO(data)
            )

            image.verify()

            image = Image.open(
                BytesIO(data)
            ).convert("RGB")

            image.thumbnail((900, 1200))

            buffer = BytesIO()

            image.save(
                buffer,
                format="JPEG",
                quality=85
            )

            filename = f"{product.sku}.jpg"

            product.image.save(
                filename,
                ContentFile(buffer.getvalue()),
                save=True
            )

            return {
                "sku": product.sku,
                "source": item.get("foreign_landing_url"),
                "creator": item.get("creator"),
                "license": item.get("license"),
                "image_url": url,
            }

        except Exception as error:
            print("Image skipped:", error)

    return None


created_count = 0
updated_images = 0
image_sources = []

for category_name, names, count, minimum, maximum in CATALOGUE:

    category, _ = Category.objects.get_or_create(
        slug=slugify(category_name),
        defaults={
            "name": category_name,
            "is_active": True,
        },
    )

    for index in range(count):

        base_name = names[index % len(names)]
        color = COLORS[index % len(COLORS)]

        name = f"{color} {base_name}"

        code = slugify(category_name).upper()
        sku = f"EZY-DEMO-{code}-{index + 1:03d}"

        price = Decimal(
            random.randrange(
                minimum,
                maximum + 1,
                50
            )
        )

        mrp = price + Decimal(
            random.choice([100, 150, 200, 300])
        )

        product, created = Product.objects.get_or_create(
            sku=sku,
            defaults={
                "category": category,
                "name": name,
                "slug": slugify(f"{name}-{sku}"),
                "short_description":
                    f"Discover our {base_name.lower()} collection.",
                "description":
                    "Demonstration catalogue item. "
                    "Image, colour, material, pricing and "
                    "availability are illustrative and must "
                    "be verified before commercial sale.",
                "price": price,
                "mrp": mrp,
                "cost_price": price * Decimal("0.60"),
                "stock": random.randint(10, 75),
                "is_active": True,
                "is_featured": index < 2,
                "is_new_arrival": index < 3,
                "meta_title": f"{name} | Ezy Smart Shop",
                "meta_description":
                    f"Explore {base_name.lower()} at Ezy Smart Shop.",
            }
        )

        if created:
            created_count += 1

        if not product.image:
            source = download_image(
                product,
                base_name,
                index
            )

            if source:
                image_sources.append(source)
                updated_images += 1

        print(
            f"{sku} | {name} | "
            f"Rs.{product.price} | "
            f"Image: {'YES' if product.image else 'NO'}"
        )

source_file = BASE / "docs" / "image_sources.json"
source_file.parent.mkdir(exist_ok=True)

existing_sources = []

if source_file.exists():
    existing_sources = json.loads(
        source_file.read_text()
    )

existing_sources.extend(image_sources)

source_file.write_text(
    json.dumps(existing_sources, indent=2)
)

print("\n==============================")
print("EZY SMART SHOP IMPORT COMPLETE")
print("==============================")
print("New products:", created_count)
print("Images downloaded:", updated_images)
print("Total products:", Product.objects.count())
print("Image sources:", source_file)
