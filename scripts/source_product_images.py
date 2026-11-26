import os
import sys
import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from products.models import Product

OUTPUT = ROOT / "docs/image_sourcing"
OUTPUT.mkdir(parents=True, exist_ok=True)

API = "https://api.openverse.org/v1/images/"

session = requests.Session()

session.headers.update({
    "User-Agent": "EzySmartShop-ImageResearch/1.0"
})

def search_images(query):

    params = {
        "q": query,
        "license": "cc0,pdm,by",
        "license_type": "commercial",
        "page_size": 5,
        "mature": "false"
    }

    response = session.get(
        API,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    results = []

    for item in response.json().get("results", []):

        if item.get("license") not in {
            "cc0", "pdm", "by"
        }:
            continue

        results.append({
            "title": item.get("title"),
            "url": item.get("url"),
            "thumbnail": item.get("thumbnail"),
            "source_page": item.get("foreign_landing_url"),
            "creator": item.get("creator"),
            "license": item.get("license"),
            "license_url": item.get("license_url"),
            "width": item.get("width"),
            "height": item.get("height"),
            "approved": False
        })

    return results


products = Product.objects.filter(
    is_active=True
).select_related("category").order_by("pk")

output_file = OUTPUT / "candidates.json"

if output_file.exists():
    records = json.loads(output_file.read_text())
else:
    records = {}

query_cache = {}

for record in records.values():
    if record.get("candidates"):
        query_cache[record["query"]] = record["candidates"]

total = products.count()

for index, product in enumerate(products, 1):

    if str(product.pk) in records:
        continue

    query = product.name

    print(
        f"[{index}/{total}] {query}",
        flush=True
    )

    try:

        if query in query_cache:
            candidates = [
                dict(item, approved=False)
                for item in query_cache[query]
            ]
        else:
            candidates = search_images(query)
            query_cache[query] = candidates
            time.sleep(6)

        records[str(product.pk)] = {
            "id": product.pk,
            "sku": product.sku,
            "name": product.name,
            "category": product.category.name,
            "query": query,
            "candidates": candidates
        }

        output_file.write_text(
            json.dumps(
                records,
                indent=2,
                ensure_ascii=False
            )
        )

        print("Candidates:", len(candidates))

    except requests.HTTPError as error:

        print("HTTP error:", error)

        if error.response.status_code == 429:
            print("API rate limit reached.")
            print("Run again later to resume.")
            break

    except requests.RequestException as error:
        print("Network error:", error)
        break

print("\nImage sourcing report saved.")
print(output_file)
