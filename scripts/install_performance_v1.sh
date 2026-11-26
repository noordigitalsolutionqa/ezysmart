#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

echo "========================================"
echo " EZY SMART SHOP PERFORMANCE ENGINE"
echo "========================================"

echo "Verifying existing project..."

python manage.py check
python manage.py test

BACKUP="backups/performance-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"

cp -r config core templates static "$BACKUP/"

mkdir -p docs/performance
mkdir -p scripts
mkdir -p static/css

echo "Backup saved: $BACKUP"

# ========================================
# PERFORMANCE CONFIGURATION
# ========================================

cat > config/performance.py <<'PY'

def configure_performance(settings):

    middleware = settings["MIDDLEWARE"]

    gzip = "django.middleware.gzip.GZipMiddleware"

    if gzip not in middleware:

        security = (
            "django.middleware.security."
            "SecurityMiddleware"
        )

        position = (
            middleware.index(security) + 1
            if security in middleware
            else 0
        )

        middleware.insert(
            position,
            gzip
        )

    settings["FILE_UPLOAD_MAX_MEMORY_SIZE"] = (
        2 * 1024 * 1024
    )

    settings["DATA_UPLOAD_MAX_MEMORY_SIZE"] = (
        2 * 1024 * 1024
    )

    # Do not enable full-page caching.
    # Customer accounts, carts and checkout
    # contain private or session-specific data.

    if not settings.get("DEBUG", True):

        storages = settings.setdefault(
            "STORAGES",
            {
                "default": {
                    "BACKEND":
                    "django.core.files.storage.FileSystemStorage"
                }
            }
        )

        current = storages.get(
            "staticfiles",
            {}
        )

        backend = current.get(
            "BACKEND",
            ""
        )

        if backend in (
            "",
            "django.contrib.staticfiles.storage.StaticFilesStorage",
        ):

            storages["staticfiles"] = {

                "BACKEND":
                "whitenoise.storage.CompressedStaticFilesStorage"

            }

PY

# ========================================
# IMAGE PERFORMANCE AUDIT
# ========================================

cat > scripts/audit_image_performance.py <<'PY'
from pathlib import Path
from PIL import Image
import json

root = Path("media")

extensions = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

results = []
total_bytes = 0

for path in root.rglob("*"):

    if not path.is_file():
        continue

    if path.suffix.lower() not in extensions:
        continue

    size = path.stat().st_size

    total_bytes += size

    try:

        with Image.open(path) as image:

            width, height = image.size

            warnings = []

            if size > 500 * 1024:

                warnings.append(
                    "LARGE_FILE"
                )

            if max(width, height) > 2000:

                warnings.append(
                    "OVERSIZED_DIMENSIONS"
                )

            if width * height > 20_000_000:

                warnings.append(
                    "EXCESSIVE_PIXEL_COUNT"
                )

            results.append({

                "file": str(path),

                "width": width,

                "height": height,

                "size_kb": round(
                    size / 1024,
                    2
                ),

                "warnings": warnings,

            })

    except Exception as error:

        results.append({

            "file": str(path),

            "size_kb": round(
                size / 1024,
                2
            ),

            "warnings": [
                "UNREADABLE_IMAGE"
            ],

            "error": str(error),

        })

results.sort(
    key=lambda item: item["size_kb"],
    reverse=True
)

report = {

    "total_images": len(results),

    "total_size_mb": round(
        total_bytes / 1024 / 1024,
        2
    ),

    "images_with_warnings": sum(
        bool(item["warnings"])
        for item in results
    ),

    "images": results,

}

destination = Path(
    "docs/performance/image_report.json"
)

destination.parent.mkdir(
    parents=True,
    exist_ok=True
)

destination.write_text(
    json.dumps(
        report,
        indent=2
    )
)

print("\nIMAGE PERFORMANCE REPORT")
print("-" * 45)

print(
    "Total images:",
    report["total_images"]
)

print(
    "Total storage:",
    report["total_size_mb"],
    "MB"
)

print(
    "Images requiring review:",
    report["images_with_warnings"]
)

print("\nLargest images:")

for item in results[:10]:

    print(
        item["size_kb"],
        "KB",
        item["file"]
    )

print("\nReport:", destination)

PY

# ========================================
# SAFE IMAGE OPTIMISATION PREVIEW
# ========================================

cat > scripts/prepare_optimized_images.py <<'PY'
from pathlib import Path
from PIL import Image, ImageOps
import json
import hashlib

source = Path("media/products")

destination = Path(
    "backups/optimized-image-preview"
)

destination.mkdir(
    parents=True,
    exist_ok=True
)

report = []

for path in source.rglob("*"):

    if not path.is_file():
        continue

    if path.suffix.lower() not in {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    }:
        continue

    if path.stat().st_size < 300 * 1024:
        continue

    try:

        with Image.open(path) as image:

            if image.width * image.height > 20_000_000:

                print("Skipped excessive pixels:", path)
                continue

            if getattr(image, "is_animated", False):

                print("Skipped animated image:", path)
                continue

            image = ImageOps.exif_transpose(image)

            image.thumbnail(
                (1200, 1500),
                Image.Resampling.LANCZOS
            )

            # Preserve transparency where necessary.
            if (
                image.mode in ("RGBA", "LA")
                or "transparency" in image.info
            ):

                print("Skipped transparent image:", path)
                continue

            image = image.convert("RGB")

            identifier = hashlib.sha256(
                str(path).encode()
            ).hexdigest()[:16]

            target = destination / (
                identifier + ".jpg"
            )

            image.save(

                target,

                format="JPEG",

                quality=85,

                optimize=True,

                progressive=True

            )

            original = path.stat().st_size

            optimized = target.stat().st_size

            if optimized >= original:

                target.unlink()
                continue

            saved = original - optimized

            report.append({

                "original": str(path),

                "preview": str(target),

                "original_bytes": original,

                "optimized_bytes": optimized,

                "saved_bytes": saved,

                "reduction_percent": round(
                    saved / original * 100,
                    2
                ),

            })

    except Exception as error:

        print(
            "Skipped:",
            path,
            error
        )

output = Path(
    "docs/performance/optimization_preview.json"
)

output.write_text(
    json.dumps(
        report,
        indent=2
    )
)

saved_bytes = sum(
    item["saved_bytes"]
    for item in report
)

print("\nIMAGE OPTIMISATION PREVIEW")

print(
    "Optimized preview images:",
    len(report)
)

print(
    "Potential savings:",
    round(saved_bytes / 1024 / 1024, 2),
    "MB"
)

print(
    "Original product images remain unchanged."
)

print(
    "Preview directory:",
    destination
)

print(
    "Report:",
    output
)

PY

# ========================================
# STATIC ASSET SIZE AUDIT
# ========================================

cat > scripts/audit_static_assets.py <<'PY'
from pathlib import Path
import gzip
import json

results = []

for folder in ("css", "js"):

    root = Path("static") / folder

    for path in root.rglob("*"):

        if not path.is_file():
            continue

        if path.suffix not in {
            ".css",
            ".js"
        }:
            continue

        data = path.read_bytes()

        compressed = gzip.compress(data)

        results.append({

            "file": str(path),

            "original_bytes": len(data),

            "gzip_bytes": len(compressed),

            "reduction_percent": round(

                (
                    1 - len(compressed) / len(data)
                ) * 100,

                2

            ) if data else 0,

        })

results.sort(

    key=lambda item: item["original_bytes"],

    reverse=True

)

original = sum(
    item["original_bytes"]
    for item in results
)

compressed = sum(
    item["gzip_bytes"]
    for item in results
)

report = {

    "total_files": len(results),

    "original_kb": round(
        original / 1024,
        2
    ),

    "gzip_kb": round(
        compressed / 1024,
        2
    ),

    "assets": results,

}

path = Path(
    "docs/performance/static_assets.json"
)

path.write_text(
    json.dumps(
        report,
        indent=2
    )
)

print("\nSTATIC ASSET REPORT")

print("Files:", len(results))

print(
    "Original size:",
    report["original_kb"],
    "KB"
)

print(
    "Estimated GZIP size:",
    report["gzip_kb"],
    "KB"
)

print("\nLargest assets:")

for item in results[:10]:

    print(

        round(
            item["original_bytes"] / 1024,
            2
        ),

        "KB",

        item["file"]

    )

print("\nReport:", path)

PY

# ========================================
# DATABASE AND PAGE PERFORMANCE AUDIT
# ========================================

cat > scripts/audit_page_performance.py <<'PY'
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

PY

# ========================================
# DATABASE INDEX AUDIT
# ========================================

cat > scripts/audit_database_indexes.py <<'PY'
import os
import sys
import json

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

from django.db import connection

results = {}

with connection.cursor() as cursor:

    tables = connection.introspection.table_names(
        cursor
    )

    for table in tables:

        if not table.startswith((

            "products_",

            "orders_",

            "inventory_",

            "wishlist_",

            "accounts_",

            "payments_",

            "discovery_",

        )):

            continue

        constraints = (
            connection.introspection.get_constraints(
                cursor,
                table
            )
        )

        indexes = []

        for name, details in constraints.items():

            if (

                details.get("index")

                or details.get("unique")

                or details.get("primary_key")

            ):

                indexes.append({

                    "name": name,

                    "columns":
                        details.get("columns", []),

                    "unique":
                        details.get("unique", False),

                    "primary_key":
                        details.get("primary_key", False),

                })

        results[table] = indexes

        print(

            table,

            ":",

            len(indexes),

            "indexes or unique constraints"

        )

output = Path(
    "docs/performance/database_indexes.json"
)

output.write_text(
    json.dumps(
        results,
        indent=2
    )
)

print("\nReport:", output)

PY

# ========================================
# LIGHTWEIGHT IMAGE RENDERING
# ========================================

cat > static/css/performance.css <<'CSS'

.ezy-product-photo,
.ezy-bag-photo,
.luxe-bag-photo {
    aspect-ratio: 4 / 5;
}

.ezy-product-photo img,
.luxe-bag-photo img {
    display: block;
    width: 100%;
    height: 100%;
}

.ezy-product-card,
.luxe-bag-item {
    min-width: 0;
}

img {
    max-width: 100%;
}

@media(prefers-reduced-motion:reduce) {

    .ezy-product-card,
    .ezy-product-card img,
    .ezy-hero,
    .ezy-category,
    .luxe-bag-item {

        animation: none !important;
        transition: none !important;

    }

}

CSS

# ========================================
# ACTIVATE PERFORMANCE SETTINGS
# ========================================

rollback() {

    echo ""
    echo "Verification failed."
    echo "Restoring previous configuration."

    cp "$BACKUP/config/settings.py" \
       config/settings.py

    cp "$BACKUP/templates/base.html" \
       templates/base.html

    if [ -f "$BACKUP/templates/components/premium_product.html" ]; then

        cp "$BACKUP/templates/components/premium_product.html" \
           templates/components/premium_product.html

    fi

    rm -f core/test_performance_v1.py

    echo "Previous configuration restored."
    echo "Backup: $BACKUP"

}

trap 'rollback' ERR

python - <<'PY'
from pathlib import Path
import hashlib
import re

settings = Path("config/settings.py")

source = settings.read_text()

marker = "# EZY PERFORMANCE CONFIGURATION"

if marker not in source:

    source += """

# EZY PERFORMANCE CONFIGURATION
from config.performance import configure_performance
configure_performance(globals())

"""

    compile(
        source,
        str(settings),
        "exec"
    )

    settings.write_text(source)

base = Path("templates/base.html")

text = base.read_text()

if "</head>" not in text:

    raise SystemExit(
        "Base template head not found."
    )

css = Path("static/css/performance.css")

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

text = re.sub(

    r'<link\b[^>]*performance\.css[^>]*>',

    "",

    text,

    flags=re.I | re.S

)

link = (

    '<link rel="stylesheet" href="'

    "{% static 'css/performance.css' %}"

    f'?v={version}">'

)

text = text.replace(

    "</head>",

    link + "\n</head>",

    1

)

base.write_text(text)

# Add asynchronous decoding only to images
# already marked for lazy loading.

card = Path(
    "templates/components/premium_product.html"
)

if card.exists():

    content = card.read_text()

    def optimize_tag(match):

        tag = match.group(0)

        if (

            re.search(
                r'\bloading\s*=\s*["\']lazy["\']',
                tag
            )

            and not re.search(
                r'\bdecoding\s*=',
                tag
            )

        ):

            return tag.replace(

                "<img",

                '<img decoding="async"',

                1

            )

        return tag

    content = re.sub(

        r"<img\b[^>]*>",

        optimize_tag,

        content,

        flags=re.I | re.S

    )

    card.write_text(content)

print("Performance configuration activated.")

PY

# ========================================
# PERFORMANCE AND PRIVACY TESTS
# ========================================

cat > core/test_performance_v1.py <<'PY'
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PerformanceTests(TestCase):

    def test_gzip_middleware_enabled(self):

        self.assertIn(

            "django.middleware.gzip.GZipMiddleware",

            settings.MIDDLEWARE

        )

    def test_homepage_available(self):

        response = self.client.get("/")

        self.assertEqual(
            response.status_code,
            200
        )

    def test_catalogue_available(self):

        response = self.client.get(
            reverse("products:list")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_cart_available(self):

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_account_private_cache(self):

        user = get_user_model().objects.create_user(
            username="performance-private-test"
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(

            "no-store",

            response.headers.get(
                "Cache-Control",
                ""
            )

        )

    def test_guest_account_redirect(self):

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.status_code,
            302
        )

PY

echo ""
echo "Running verification..."

python manage.py check

python manage.py test core.test_performance_v1

python manage.py test

python manage.py collectstatic --noinput

trap - ERR

echo ""
echo "Generating performance reports..."

python scripts/audit_image_performance.py

python scripts/prepare_optimized_images.py

python scripts/audit_static_assets.py

python scripts/audit_database_indexes.py

python scripts/audit_page_performance.py

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PERFORMANCE UPDATE COMPLETE"
echo "========================================"
echo ""
echo "Reports: docs/performance/"
echo "Backup: $BACKUP"
echo ""
echo "Original product images preserved."
echo "No database migration required."
echo "No additional server started."
echo ""

