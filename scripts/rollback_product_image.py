import os
import sys
import json
import argparse

from pathlib import Path
from datetime import datetime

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

parser.add_argument("--sku", required=True)
parser.add_argument("--apply", action="store_true")

args = parser.parse_args()

manifest = ROOT / "docs/image_sourcing/applied.json"

if not manifest.exists():
    raise SystemExit("Image manifest not found.")

records = json.loads(manifest.read_text())

product = Product.objects.get(sku=args.sku)

key = str(product.pk)

record = records.get(key)

if not record:
    raise SystemExit("No approved image history found.")

if str(product.image) != record.get("new_image"):
    raise SystemExit("Current image has changed. Rollback stopped.")

previous = record.get("previous_image", "")

if previous and not product.image.storage.exists(previous):

    raise SystemExit("Previous image file is missing.")

print("Product:", product.name)
print("Current:", product.image)
print("Restore:", previous or "No image")

if not args.apply:

    print("PREVIEW ONLY. Add --apply to restore.")
    raise SystemExit(0)

backup = manifest.with_name(
    "applied-backup-"
    + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    + ".json"
)

backup.write_text(manifest.read_text())

product.image = previous
product.save(update_fields=["image"])

records.pop(key)

temporary = manifest.with_suffix(".tmp")

temporary.write_text(
    json.dumps(
        records,
        indent=2,
        ensure_ascii=False
    )
)

temporary.replace(manifest)

print("SUCCESS: Previous image restored.")
print("Manifest backup:", backup)
