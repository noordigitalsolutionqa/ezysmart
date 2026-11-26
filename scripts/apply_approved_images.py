import os
import sys
import json
import uuid
import hashlib
import argparse

from pathlib import Path
from io import BytesIO
from datetime import datetime, timezone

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
from products.models import Product

parser = argparse.ArgumentParser()

parser.add_argument(
    "--apply",
    action="store_true"
)

args = parser.parse_args()

SOURCE = ROOT / "docs/image_sourcing/approved.json"

MANIFEST = ROOT / "docs/image_sourcing/applied.json"

if not SOURCE.exists():
    raise SystemExit("No approved images found.")

approved = json.loads(SOURCE.read_text())

applied = (
    json.loads(MANIFEST.read_text())
    if MANIFEST.exists()
    else {}
)

MAX_BYTES = 10 * 1024 * 1024

Image.MAX_IMAGE_PIXELS = 20_000_000

success = 0
failed = 0

for key, record in approved.items():

    try:

        product = Product.objects.get(
            pk=record["id"],
            sku=record["sku"]
        )

        candidate = record["image"]

        if product.name != record["name"]:
            raise ValueError(
                "Product name changed. Review again."
            )

        if candidate.get("license") not in {
            "cc0", "pdm", "by"
        }:
            raise ValueError("Licence not permitted.")

        if not candidate.get("source_page"):
            raise ValueError("Missing original source.")

        if candidate.get("license") == "by" and not (
            candidate.get("creator")
            and candidate.get("license_url")
        ):
            raise ValueError(
                "Missing attribution information."
            )

        url = candidate["url"]

        if not url.startswith("https://"):
            raise ValueError("HTTPS image required.")

        if key in applied and (
            applied[key].get("source_url") == url
            and applied[key].get("new_image")
                == str(product.image)
            and product.image.storage.exists(
                product.image.name
            )
        ):

            print("SKIP: Already applied:", product.sku)
            continue

        print("PROCESS:", product.name)

        if not args.apply:

            print("PREVIEW:", url)
            continue

        with requests.get(
            url,
            stream=True,
            timeout=(10, 30),
            allow_redirects=False
        ) as response:

            if response.status_code != 200:
                raise ValueError(
                    f"Image HTTP {response.status_code}"
                )

            data = bytearray()

            for chunk in response.iter_content(65536):

                data.extend(chunk)

                if len(data) > MAX_BYTES:
                    raise ValueError("Image too large.")

        with Image.open(BytesIO(data)) as source:

            if source.format not in {
                "JPEG", "PNG", "WEBP"
            }:
                raise ValueError(
                    "Unsupported image format."
                )

            if source.width * source.height > 20_000_000:
                raise ValueError("Too many pixels.")

            if min(source.size) < 500:
                raise ValueError(
                    "Image resolution too low."
                )

            source = ImageOps.exif_transpose(source)
            source = source.convert("RGBA")

            source.thumbnail(
                (800, 1000),
                Image.Resampling.LANCZOS
            )

            canvas = Image.new(
                "RGB",
                (800, 1000),
                "#FFFFFF"
            )

            position = (
                (800 - source.width) // 2,
                (1000 - source.height) // 2
            )

            canvas.paste(
                source,
                position,
                source
            )

            buffer = BytesIO()

            try:
                canvas.save(
                    buffer,
                    format="WEBP",
                    quality=85,
                    method=6
                )
                extension = "webp"

            except (KeyError, OSError, ValueError):
                buffer = BytesIO()
                canvas.save(
                    buffer,
                    format="JPEG",
                    quality=90,
                    optimize=True
                )
                extension = "jpg"

            print("Output format:", extension)

        optimized = buffer.getvalue()

        digest = hashlib.sha256(
            optimized
        ).hexdigest()

        duplicate = next(
            (
                item for other, item in applied.items()
                if other != key
                and item.get("sha256") == digest
            ),
            None
        )

        if duplicate:
            raise ValueError(
                "Duplicate photograph requires review."
            )

        previous = str(product.image)

        filename = (
            f"verified/{product.pk}-"
            f"{uuid.uuid4().hex[:12]}.{extension}"
        )

        product.image.save(
            filename,
            ContentFile(optimized),
            save=False
        )

        product.save(update_fields=["image"])

        applied[key] = {
            "sku": product.sku,
            "name": product.name,
            "previous_image": previous,
            "new_image": str(product.image),
            "source_url": url,
            "source_page": candidate.get("source_page"),
            "title": candidate.get("title"),
            "creator": candidate.get("creator"),
            "license": candidate.get("license"),
            "license_url": candidate.get("license_url"),
            "modifications": f"Resized, padded, converted to {extension.upper()}",
            "sha256": digest,
            "applied_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        temporary = MANIFEST.with_suffix(".tmp")

        temporary.write_text(
            json.dumps(
                applied,
                indent=2,
                ensure_ascii=False
            )
        )

        temporary.replace(MANIFEST)

        success += 1

        print("SUCCESS:", product.image.name)
        print("Size:", len(optimized), "bytes")

    except Exception as error:

        failed += 1

        print("FAILED:", record.get("sku"), error)

print("\nApplied:", success)
print("Failed:", failed)
print("Mode:", "APPLY" if args.apply else "PREVIEW")
