#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

mkdir -p docs/storefront-audit

echo "========================================"
echo " EZY SMART SHOP"
echo " FINAL STOREFRONT INTEGRATION AUDIT"
echo "========================================"

echo ""
echo "Checking Django configuration..."

python manage.py check

echo ""
echo "Checking database migrations..."

python manage.py makemigrations --check --dry-run

python manage.py migrate --check

echo ""
echo "Running complete project tests..."

python manage.py test

# ========================================
# STOREFRONT INTEGRATION AUDIT ENGINE
# ========================================

cat > scripts/audit_storefront.py <<'PY'
import os
import sys
import json
import re

from pathlib import Path
from datetime import datetime
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

sys.path.insert(0, str(Path.cwd()))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django

django.setup()

from django.conf import settings
from django.apps import apps
from django.test import Client
from django.urls import reverse, resolve
from django.template.loader import get_template
from django.contrib.staticfiles import finders
from django.db.models import F

from products.models import Product, Category

report = {

    "generated_at": datetime.now().isoformat(),

    "project": "EZY SMART SHOP",

    "checks": [],

    "pages": [],

    "catalogue": {},

    "templates": {},

    "static_assets": {},

    "navigation": {},

    "installed_modules": [],

    "configuration": {}

}


def record(name, status, details=""):

    report["checks"].append({

        "name": name,

        "status": status,

        "details": details

    })

    print(
        f"[{status}] {name}: {details}"
    )


# ========================================
# INSTALLED APPLICATIONS
# ========================================

print("\nINSTALLED APPLICATIONS")
print("-" * 45)

modules = [

    "core",
    "accounts",
    "products",
    "inventory",
    "cart",
    "wishlist",
    "orders",
    "payments",
    "shipping",
    "marketing",
    "dashboard",
    "support",
    "procurement",
    "accounting",
    "reviews",
    "loyalty",
    "notifications",
    "discovery",
    "assistant",
    "pwa",
    "seo",
    "hardening"

]

installed = {

    app.label

    for app in apps.get_app_configs()

}

for module in modules:

    available = module in installed

    report["installed_modules"].append({

        "module": module,

        "installed": available

    })

    record(

        module,

        "PASS" if available else "WARNING",

        "Registered" if available else "Not registered"

    )


# ========================================
# PRODUCT CATALOGUE AUDIT
# ========================================

print("\nPRODUCT CATALOGUE")
print("-" * 45)

active = Product.objects.filter(
    is_active=True,
    category__is_active=True
)

catalogue = {

    "total_products":
        Product.objects.count(),

    "active_products":
        active.count(),

    "active_categories":
        Category.objects.filter(
            is_active=True
        ).count(),

    "featured_products":
        active.filter(
            is_featured=True
        ).count(),

    "new_arrivals":
        active.filter(
            is_new_arrival=True
        ).count(),

    "demo_products":
        active.filter(
            sku__startswith="EZY-DEMO-"
        ).count(),

    "products_without_main_image": 0,

    "missing_image_files": [],

    "zero_price_products": [],

    "mrp_below_selling_price": [],

    "unavailable_products": [],

    "category_summary": []

}

for product in active.prefetch_related(
    "variants"
):

    if not product.image:

        catalogue[
            "products_without_main_image"
        ] += 1

    else:

        try:

            exists = product.image.storage.exists(
                product.image.name
            )

        except Exception:

            exists = False

        if not exists:

            catalogue[
                "missing_image_files"
            ].append(product.sku)

    if product.price <= 0:

        catalogue[
            "zero_price_products"
        ].append(product.sku)

    if (
        product.mrp is not None
        and product.mrp < product.price
    ):

        catalogue[
            "mrp_below_selling_price"
        ].append(product.sku)

    variants = list(
        product.variants.all()
    )

    if variants:

        available = any(

            variant.is_active
            and variant.stock > 0

            for variant in variants

        )

    else:

        available = product.stock > 0

    if not available:

        catalogue[
            "unavailable_products"
        ].append(product.sku)


for category in Category.objects.filter(
    is_active=True
):

    products = active.filter(
        category=category
    )

    catalogue["category_summary"].append({

        "name": category.name,

        "products": products.count(),

        "without_main_image": products.filter(
            image=""
        ).count()

    })


report["catalogue"] = catalogue

record(

    "Active products",

    "PASS" if catalogue["active_products"]
    else "WARNING",

    str(catalogue["active_products"])

)

record(

    "Demo catalogue",

    "WARNING" if catalogue["demo_products"]
    else "PASS",

    f'{catalogue["demo_products"]} demo products'

)

record(

    "Missing main images",

    "WARNING"
    if catalogue["products_without_main_image"]
    else "PASS",

    str(catalogue["products_without_main_image"])

)

record(

    "Missing image files",

    "WARNING"
    if catalogue["missing_image_files"]
    else "PASS",

    str(len(catalogue["missing_image_files"]))

)

record(

    "Pricing review",

    "WARNING"

    if (

        catalogue["zero_price_products"]

        or catalogue["mrp_below_selling_price"]

    )

    else "PASS",

    "Base product pricing checked"

)


# ========================================
# TEMPLATE COMPILATION
# ========================================

print("\nTEMPLATE COMPILATION")
print("-" * 45)

template_root = Path("templates")

template_errors = []
template_count = 0

for path in template_root.rglob("*.html"):

    name = path.relative_to(
        template_root
    ).as_posix()

    template_count += 1

    try:

        get_template(name)

    except Exception as error:

        template_errors.append({

            "template": name,

            "error": str(error)

        })

report["templates"] = {

    "total": template_count,

    "errors": template_errors

}

record(

    "Template compilation",

    "FAIL" if template_errors else "PASS",

    f"{template_count} templates; "
    f"{len(template_errors)} errors"

)


# ========================================
# HTML LINK AND ASSET PARSER
# ========================================

class StorefrontParser(HTMLParser):

    def __init__(self):

        super().__init__()

        self.links = []
        self.styles = []
        self.scripts = []
        self.images = []

    def handle_starttag(self, tag, attrs):

        attributes = dict(attrs)

        if tag == "a":

            href = attributes.get("href")

            if href:

                self.links.append(href)

        elif tag == "link":

            if "stylesheet" in (
                attributes.get("rel", "").split()
            ):

                href = attributes.get("href")

                if href:

                    self.styles.append(href)

        elif tag == "script":

            src = attributes.get("src")

            if src:

                self.scripts.append(src)

        elif tag == "img":

            src = attributes.get("src")

            if src:

                self.images.append(src)


# ========================================
# PUBLIC AND PROTECTED PAGE AUDIT
# ========================================

print("\nPAGE INTEGRATION")
print("-" * 45)

client = Client(

    HTTP_HOST="localhost",

    HTTP_DNT="1",

    HTTP_SEC_GPC="1"

)

pages = [

    ("Homepage", "/", 200),

    ("Catalogue", "products:list", 200),

    ("Search", "discovery:search", 200),

    ("Shopping bag", "cart:detail", 200),

    ("Login", "accounts:login", 200),

    ("Registration", "accounts:register", 200),

    ("Customer dashboard", "accounts:dashboard", 302),

    ("Wishlist", "wishlist:detail", 302),

    ("Checkout", "orders:checkout", 302),

    ("Collections", "collection_directory", 200)

]

sample = active.first()

if sample:

    try:

        pages.append((

            "Product detail",

            reverse(

                "products:detail",

                args=[sample.slug]

            ),

            200

        ))

    except Exception as error:

        record(

            "Product detail route",

            "FAIL",

            str(error)

        )

all_links = set()
all_assets = set()
duplicate_assets = []
image_references = set()

for name, target, expected in pages:

    try:

        url = (

            target

            if target.startswith("/")

            else reverse(target)

        )

    except Exception as error:

        record(

            name,

            "WARNING"
            if name == "Collections"
            else "FAIL",

            f"Route unavailable: {error}"

        )

        continue

    try:

        response = client.get(url)

        status = response.status_code

        result = {

            "page": name,

            "url": url,

            "expected": expected,

            "actual": status,

            "passed": status == expected

        }

        report["pages"].append(result)

        record(

            name,

            "PASS" if status == expected else "FAIL",

            f"HTTP {status}; expected {expected}"

        )

        if status != 200:

            continue

        if "text/html" not in response.get(
            "Content-Type", ""
        ):

            continue

        parser = StorefrontParser()

        parser.feed(

            response.content.decode(
                response.charset,
                errors="replace"
            )

        )

        all_links.update(parser.links)

        all_assets.update(
            parser.styles + parser.scripts
        )

        image_references.update(
            parser.images
        )

        assets = [

            urlsplit(asset).path

            for asset in (
                parser.styles + parser.scripts
            )

        ]

        for asset, count in Counter(
            assets
        ).items():

            if count > 1:

                duplicate_assets.append({

                    "page": name,

                    "asset": asset,

                    "count": count

                })

    except Exception as error:

        record(

            name,

            "FAIL",

            str(error)

        )


# ========================================
# INTERNAL NAVIGATION AUDIT
# ========================================

print("\nINTERNAL NAVIGATION")
print("-" * 45)

unresolved = []

for link in sorted(all_links):

    parts = urlsplit(link)

    if parts.scheme or parts.netloc:

        continue

    if not parts.path.startswith("/"):

        continue

    if parts.path.startswith((

        settings.STATIC_URL,

        settings.MEDIA_URL

    )):

        continue

    try:

        resolve(
            unquote(parts.path)
        )

    except Exception:

        unresolved.append(link)

report["navigation"] = {

    "unique_links": len(all_links),

    "unresolved_internal_links": unresolved

}

record(

    "Internal navigation",

    "WARNING" if unresolved else "PASS",

    f"{len(unresolved)} unresolved links"

)


# ========================================
# STATIC ASSET AUDIT
# ========================================

print("\nSTATIC ASSETS")
print("-" * 45)

missing_assets = []

for asset in sorted(all_assets):

    parts = urlsplit(asset)

    if parts.scheme or parts.netloc:

        continue

    path = unquote(parts.path)

    if not path.startswith(
        settings.STATIC_URL
    ):

        continue

    relative = path[
        len(settings.STATIC_URL):
    ]

    if not finders.find(relative):

        missing_assets.append(asset)


missing_rendered_images = []

for image in sorted(image_references):

    parts = urlsplit(image)

    if parts.scheme or parts.netloc:

        continue

    path = unquote(parts.path)

    if path.startswith(settings.STATIC_URL):

        relative = path[
            len(settings.STATIC_URL):
        ]

        if not finders.find(relative):

            missing_rendered_images.append(image)

    elif path.startswith(settings.MEDIA_URL):

        relative = path[
            len(settings.MEDIA_URL):
        ]

        root = Path(
            settings.MEDIA_ROOT
        ).resolve()

        candidate = (
            root / relative
        ).resolve()

        if (

            not candidate.is_relative_to(root)

            or not candidate.is_file()

        ):

            missing_rendered_images.append(image)


report["static_assets"] = {

    "unique_assets": len(all_assets),

    "missing_assets": missing_assets,

    "duplicate_assets": duplicate_assets,

    "missing_rendered_images":
        missing_rendered_images

}

record(

    "Static asset availability",

    "FAIL" if missing_assets else "PASS",

    f"{len(missing_assets)} missing assets"

)

record(

    "Duplicate asset references",

    "WARNING" if duplicate_assets else "PASS",

    str(len(duplicate_assets))

)

record(

    "Rendered image availability",

    "WARNING" if missing_rendered_images else "PASS",

    str(len(missing_rendered_images))

)


# ========================================
# CONFIGURATION REVIEW
# ========================================

print("\nCONFIGURATION REVIEW")
print("-" * 45)

database_engine = settings.DATABASES[
    "default"
]["ENGINE"]

report["configuration"] = {

    "debug": settings.DEBUG,

    "database_engine": database_engine,

    "timezone": settings.TIME_ZONE,

    "session_cookie_secure":
        settings.SESSION_COOKIE_SECURE,

    "csrf_cookie_secure":
        settings.CSRF_COOKIE_SECURE,

    "ssl_redirect":
        settings.SECURE_SSL_REDIRECT,

    "hsts_seconds":
        settings.SECURE_HSTS_SECONDS

}

record(

    "Development mode",

    "WARNING" if settings.DEBUG else "PASS",

    f"DEBUG={settings.DEBUG}"

)

record(

    "Database engine",

    "WARNING"
    if "sqlite" in database_engine
    else "PASS",

    database_engine

)

record(

    "Secure session cookies",

    "PASS"
    if settings.SESSION_COOKIE_SECURE
    else "WARNING",

    str(settings.SESSION_COOKIE_SECURE)

)

record(

    "Secure CSRF cookies",

    "PASS"
    if settings.CSRF_COOKIE_SECURE
    else "WARNING",

    str(settings.CSRF_COOKIE_SECURE)

)


# ========================================
# FINAL REPORT
# ========================================

summary = Counter(

    check["status"]

    for check in report["checks"]

)

report["summary"] = {

    "passed": summary["PASS"],

    "warnings": summary["WARNING"],

    "failed": summary["FAIL"]

}

destination = Path(
    "docs/storefront-audit/integration_report.json"
)

destination.write_text(

    json.dumps(

        report,

        indent=2,

        ensure_ascii=False

    )

)

lines = [

    "EZY SMART SHOP",

    "STOREFRONT INTEGRATION REPORT",

    "=" * 45,

    ""

]

for check in report["checks"]:

    lines.append(

        f'[{check["status"]}] '

        f'{check["name"]}: '

        f'{check["details"]}'

    )

lines.extend([

    "",

    "=" * 45,

    f'Passed: {summary["PASS"]}',

    f'Warnings: {summary["WARNING"]}',

    f'Failed: {summary["FAIL"]}'

])

Path(

    "docs/storefront-audit/summary.txt"

).write_text(

    "\n".join(lines)

)

print("\n========================================")
print(" AUDIT SUMMARY")
print("========================================")

print("Passed:", summary["PASS"])
print("Warnings:", summary["WARNING"])
print("Failed:", summary["FAIL"])

print("\nDetailed report:", destination)

print(
    "Summary: docs/storefront-audit/summary.txt"
)

if summary["FAIL"]:

    raise SystemExit(1)

PY

echo ""
echo "Running storefront integration audit..."

AUDIT_STATUS=0

python scripts/audit_storefront.py || AUDIT_STATUS=$?

echo ""
echo "Running Django deployment security review..."

python manage.py check --deploy \
    > docs/storefront-audit/deployment_review.txt 2>&1

cat docs/storefront-audit/deployment_review.txt

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " STOREFRONT AUDIT FINISHED"
echo "========================================"

echo ""
echo "Reports saved in:"
echo "docs/storefront-audit/"
echo ""

if [ "$AUDIT_STATUS" -ne 0 ]; then

    echo "Integration issues detected."
    echo "Review the reports before deployment."

    exit "$AUDIT_STATUS"

fi

echo "No failed integration checks detected."
echo "Review warnings before production deployment."
echo "No database migrations applied."
echo "No additional server started."

