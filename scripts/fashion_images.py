import os
import sys
import json
import time
import random
import hashlib
import argparse

from pathlib import Path
from io import BytesIO
from urllib.parse import urlsplit

import requests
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
from products.models import Product, Category

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()

QUERIES = {
    "Kurtis": [
        "Indian woman kurta",
        "Indian ethnic fashion"
    ],
    "Sarees": [
        "Indian woman saree",
        "sari fashion model"
    ],
    "Salwar Suits": [
        "salwar kameez woman",
        "Indian traditional dress"
    ],
    "Co-ord Sets": [
        "woman matching outfit",
        "women fashion outfit"
    ],
    "Western Wear": [
        "woman fashion model",
        "woman casual outfit"
    ],
    "Nightwear": [
        "women pajamas",
        "woman sleepwear"
    ],
    "Jewellery": [
        "woman wearing jewellery",
        "Indian necklace earrings"
    ],
    "Handbags": [
        "woman handbag fashion",
        "fashion handbag"
    ],
    "Footwear": [
        "women fashion sandals",
        "women shoes fashion"
    ],
    "Hair Accessories": [
        "woman hair accessories",
        "hair clip hairstyle"
    ],
    "Beauty and Makeup": [
        "woman makeup beauty",
        "cosmetics beauty photography"
    ]
}

folder = ROOT / "docs/image_sourcing"
folder.mkdir(parents=True, exist_ok=True)

manifest = folder / "fashion_manifest.json"

records = (
    json.loads(manifest.read_text())
    if manifest.exists()
    else {}
)

session = requests.Session()

session.headers.update({
    "User-Agent": "EzySmartShop-DemoFashion/1.0"
})

Image.MAX_IMAGE_PIXELS = 20_000_000

def save_manifest():

    temp = manifest.with_suffix(".tmp")

    temp.write_text(
        json.dumps(records, indent=2, ensure_ascii=False)
    )

    temp.replace(manifest)

def search(query):

    response = session.get(
        "https://api.openverse.org/v1/images/",
        params={
            "q": query,
            "license": "cc0,pdm,by",
            "page_size": 20,
            "mature": "false"
        },
        timeout=30
    )

    response.raise_for_status()

    results = []

    for item in response.json().get("results", []):

        if item.get("license") not in {
            "cc0", "pdm", "by"
        }:
            continue

        if not item.get("foreign_landing_url"):
            continue

        if item.get("license") == "by" and not (
            item.get("creator")
            and item.get("license_url")
        ):
            continue

        if min(
            item.get("width") or 0,
            item.get("height") or 0
        ) < 400:
            continue

        results.append(item)

    return results

def download(item):

    url = item["url"]
    parsed = urlsplit(url)

    allowed_hosts = {
        "upload.wikimedia.org",
        "live.staticflickr.com",
        "images.pexels.com",
        "cdn.pixabay.com"
    }

    if (
        parsed.scheme != "https"
        or parsed.hostname not in allowed_hosts
        or parsed.username
        or parsed.password
        or parsed.port not in (None, 443)
    ):
        raise ValueError("Unsupported image host")

    data = bytearray()

    with session.get(
        url,
        stream=True,
        timeout=(10, 30),
        allow_redirects=False
    ) as response:

        if response.status_code != 200:
            raise ValueError(
                f"HTTP {response.status_code}"
            )

        for chunk in response.iter_content(65536):

            data.extend(chunk)

            if len(data) > 10 * 1024 * 1024:
                raise ValueError("Image too large")

    with Image.open(BytesIO(data)) as source:

        if source.format not in {"JPEG", "PNG", "WEBP"}:
            raise ValueError("Unsupported image format")

        if min(source.size) < 400:
            raise ValueError("Low resolution")

        if source.width * source.height > 20_000_000:
            raise ValueError("Too many pixels")

        image = ImageOps.exif_transpose(source)
        image = image.convert("RGB")

        image.thumbnail(
            (800, 1000),
            Image.Resampling.LANCZOS
        )

        canvas = Image.new(
            "RGB", (800, 1000), "#FFFFFF"
        )

        canvas.paste(
            image,
            (
                (800 - image.width) // 2,
                (1000 - image.height) // 2
            )
        )

        output = BytesIO()

        canvas.save(
            output,
            format="JPEG",
            quality=88,
            optimize=True
        )

    return output.getvalue()

total = 0

for category in Category.objects.filter(
    is_active=True
).order_by("name"):

    queries = QUERIES.get(category.name)

    if not queries:
        continue

    products = list(
        Product.objects.filter(
            category=category,
            is_active=True,
            sku__startswith="EZY-DEMO-"
        )
    )

    products = [
        p for p in products
        if str(p.pk) not in records
    ]

    if not products:
        continue

    print("\nCATEGORY:", category.name)
    print("Demo products:", len(products))

    if not args.apply:
        continue

    candidates = {}

    try:

        for query in queries:

            for item in search(query):
                candidates[item["url"]] = item

            time.sleep(6)

    except requests.RequestException as error:

        print("Search stopped:", error)
        break

    pool = []

    choices = list(candidates.values())
    random.shuffle(choices)

    hashes = set()

    for item in choices:

        if len(pool) >= 12:
            break

        try:

            image = download(item)

            digest = hashlib.sha256(image).hexdigest()

            if digest in hashes:
                continue

            hashes.add(digest)

            pool.append((image, item, digest))

            print("Downloaded:", len(pool))

        except Exception as error:

            print("Skipped:", error)

    if not pool:

        print("No usable images. Category unchanged.")
        continue

    random.shuffle(pool)

    for index, product in enumerate(products):

        image, source, digest = pool[index % len(pool)]

        previous = str(product.image)

        filename = (
            f"fashion/{product.pk}-{digest[:12]}.jpg"
        )

        product.image.save(
            filename,
            ContentFile(image),
            save=False
        )

        product.save(update_fields=["image"])

        records[str(product.pk)] = {
            "sku": product.sku,
            "name": product.name,
            "category": category.name,
            "previous_image": previous,
            "new_image": str(product.image),
            "source_url": source.get("url"),
            "source_page": source.get("foreign_landing_url"),
            "title": source.get("title"),
            "creator": source.get("creator"),
            "license": source.get("license"),
            "license_url": source.get("license_url"),
            "sha256": digest,
            "modifications": "Resized, padded and converted to JPEG",
            "illustrative": True
        }

        save_manifest()

        total += 1

        print("UPDATED:", product.sku)

print("\nProducts updated:", total)
print("Mode:", "APPLY" if args.apply else "PREVIEW")
