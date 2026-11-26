import os
import sys
import json
import time
import argparse

from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent

os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from products.models import Product

parser = argparse.ArgumentParser()
parser.add_argument("--limit", type=int, default=10)
args = parser.parse_args()

folder = ROOT / "docs/image_sourcing"
folder.mkdir(parents=True, exist_ok=True)

target = folder / "candidates.json"

def load(path):
    return json.loads(path.read_text()) if path.exists() else {}

records = load(target)
applied = load(folder / "applied.json")

session = requests.Session()

session.headers.update({
    "User-Agent": "EzySmartShop-ImageResearch/2.0"
})

colours = [
    "Emerald Green",
    "Pastel Pink",
    "Rose Pink",
    "Navy Blue",
    "Lavender",
    "Mustard",
    "Maroon",
    "Ivory",
    "Beige",
    "Black"
]

def queries(product):

    name = product.name
    generic = name

    for colour in colours:
        if name.lower().startswith(colour.lower() + " "):
            generic = name[len(colour):].strip()
            break

    return list(dict.fromkeys([
        name,
        generic,
        f"{generic} product photography"
    ]))

def valid(item):

    if item.get("license") not in {"cc0", "pdm", "by"}:
        return False

    if not item.get("foreign_landing_url"):
        return False

    if not str(item.get("url", "")).startswith("https://"):
        return False

    if min(
        item.get("width") or 0,
        item.get("height") or 0
    ) < 500:
        return False

    if item.get("license") == "by":
        if not item.get("creator") or not item.get("license_url"):
            return False

    return True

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

    return [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "thumbnail": item.get("thumbnail"),
            "source_page": item.get("foreign_landing_url"),
            "creator": item.get("creator"),
            "license": item.get("license"),
            "license_url": item.get("license_url"),
            "width": item.get("width"),
            "height": item.get("height"),
            "search_query": query,
            "approved": False
        }
        for item in response.json().get("results", [])
        if valid(item)
    ]

products = Product.objects.filter(
    is_active=True,
    category__is_active=True
).select_related("category").order_by("pk")

processed = 0

for product in products:

    key = str(product.pk)

    if key in applied:
        continue

    if records.get(key, {}).get("smart_search_completed"):
        continue

    if processed >= args.limit:
        break

    print("\nSEARCH:", product.name, flush=True)

    candidates = {}

    try:

        for query in queries(product):

            print("Query:", query, flush=True)

            for item in search(query):
                candidates[item["url"]] = item

            time.sleep(6)

            if len(candidates) >= 10:
                break

    except requests.RequestException as error:

        print("Search interrupted:", error)
        print("Run the command again later.")
        break

    records[key] = {
        "id": product.pk,
        "sku": product.sku,
        "name": product.name,
        "category": product.category.name,
        "query": product.name,
        "smart_search_completed": True,
        "candidates": list(candidates.values())[:15]
    }

    temporary = target.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            records,
            indent=2,
            ensure_ascii=False
        )
    )

    temporary.replace(target)

    processed += 1

    print("Qualified candidates:", len(candidates))

print("\nProducts processed:", processed)
print("Report:", target)
