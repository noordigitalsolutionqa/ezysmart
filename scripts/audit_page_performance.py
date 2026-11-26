import os
import sys
import json
import time

from pathlib import Path

sys.path.insert(
    0,
    str(Path.cwd())
)

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django

django.setup()

from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.db import connection
from django.urls import reverse, NoReverseMatch
from products.models import Product


client = Client(
    HTTP_HOST="localhost"
)

pages = [

    ("Homepage", "/"),

    ("Product Catalogue", "products:list"),

    ("Product Search", "discovery:search"),

    ("Shopping Bag", "cart:detail"),

    ("Customer Login", "accounts:login"),

]

product = Product.objects.filter(

    is_active=True,

    category__is_active=True

).first()

if product:

    try:

        pages.append((

            "Product Detail",

            reverse(
                "products:detail",
                args=[product.slug]
            )

        ))

    except NoReverseMatch:

        pass

results = []

for name, target in pages:

    try:

        url = (

            target

            if target.startswith("/")

            else reverse(target)

        )

    except NoReverseMatch:

        print("Skipped missing route:", target)
        continue

    samples = []

    for attempt in range(3):

        with CaptureQueriesContext(connection) as queries:

            started = time.perf_counter()

            response = client.get(url)

            elapsed = (
                time.perf_counter() - started
            ) * 1000

        samples.append({

            "status": response.status_code,

            "milliseconds": round(
                elapsed,
                2
            ),

            "queries": len(queries),

            "response_kb": round(
                len(response.content) / 1024,
                2
            ),

        })

    result = {

        "page": name,

        "url": url,

        "samples": samples,

        "average_ms": round(

            sum(
                item["milliseconds"]
                for item in samples
            ) / len(samples),

            2

        ),

        "maximum_queries": max(
            item["queries"]
            for item in samples
        ),

    }

    results.append(result)

    print(

        name,

        "| HTTP",

        samples[-1]["status"],

        "|",

        result["average_ms"],

        "ms |",

        result["maximum_queries"],

        "queries"

    )

output = Path(
    "docs/performance/page_performance.json"
)

output.write_text(
    json.dumps(
        results,
        indent=2
    )
)

print("\nReport:", output)

if any(

    sample["status"] >= 400

    for result in results

    for sample in result["samples"]

):

    raise SystemExit(
        "One or more audited pages returned an error."
    )

