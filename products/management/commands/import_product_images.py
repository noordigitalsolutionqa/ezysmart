"""Install as products/management/commands/import_product_images.py."""

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from uuid import uuid4

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import router, transaction
from PIL import Image, ImageOps

from products.models import Product


IMAGE_FORMATS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".webp": "WEBP",
}
MAX_SOURCE_BYTES = 30 * 1024 * 1024
MAX_SOURCE_PIXELS = 40_000_000
MAX_OUTPUT_SIDE = 1600
MIN_RECOMMENDED_SIDE = 600


def optimise_image(source, destination):
    if source.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError("Source exceeds 30 MiB.")

    with Image.open(source) as original:
        if original.format != IMAGE_FORMATS[source.suffix.lower()]:
            raise ValueError("File contents do not match the image extension.")
        if original.width * original.height > MAX_SOURCE_PIXELS:
            raise ValueError("Source exceeds 40 megapixels.")
        if getattr(original, "is_animated", False):
            raise ValueError("Use a still image.")

        with ImageOps.exif_transpose(original) as corrected:
            size = corrected.size
            with corrected.convert("RGBA") as rgba:
                rgba.thumbnail((MAX_OUTPUT_SIDE, MAX_OUTPUT_SIDE), Image.Resampling.LANCZOS)
                with Image.new("RGB", rgba.size, "white") as output:
                    with rgba.getchannel("A") as alpha:
                        output.paste(rgba, mask=alpha)
                    # A fresh image carries no EXIF, GPS, or other source metadata.
                    output.save(destination, "JPEG", quality=87, optimize=True, progressive=True)
                    return size, output.size


def write_image(product, field, source, products):
    current_image = product.image.name
    generated = PurePosixPath(field.generate_filename(product, f"{product.sku}.jpg"))
    suffix = f"-{uuid4().hex}.jpg"
    prefix_length = len(generated.stem)
    if field.max_length:
        directory_length = len(generated.as_posix()) - len(generated.name)
        prefix_length = min(prefix_length, field.max_length - directory_length - len(suffix))
    if prefix_length < 1:
        raise ValueError("The image field has insufficient room for a versioned file name.")
    destination = generated.with_name(f"{generated.stem[:prefix_length]}{suffix}")

    with source.open("rb") as image_file:
        stored_name = field.storage.save(destination.as_posix(), File(image_file), max_length=field.max_length)

    try:
        with transaction.atomic(using=products.db):
            updated = products.filter(pk=product.pk, sku=product.sku, image=current_image).update(image=stored_name)
    except Exception as exc:
        # A database error can leave commit status uncertain. Retain the file for review.
        raise RuntimeError(f"Database update failed. Review stored file {stored_name}: {exc}") from exc

    if not updated:
        try:
            field.storage.delete(stored_name)
        except Exception as exc:
            raise RuntimeError(f"Product changed during import. Review stored file {stored_name}: {exc}") from exc
        raise ValueError("Product changed during import. Run the preview again.")
    return stored_name


class Command(BaseCommand):
    help = "Preview or import one optimised main product image per SKU."

    def add_arguments(self, parser):
        parser.add_argument("directory", type=Path, help="Folder containing <SKU>.jpg, .jpeg, .png or .webp files.")
        parser.add_argument("--apply", action="store_true", help="Save images and update product image fields.")
        parser.add_argument("--replace", action="store_true", help="Include products that already have a working image.")
        parser.add_argument("--report", type=Path, help="Write a JSON report to a new file.")

    def handle(self, *args, **options):
        directory = options["directory"].expanduser()
        try:
            sources = sorted(
                path for path in directory.iterdir()
                if path.is_file() and path.suffix.lower() in IMAGE_FORMATS
            )
        except OSError as exc:
            raise CommandError(f"Could not list {directory}: {exc}") from exc
        if not sources:
            raise CommandError(f"No JPEG, PNG or WebP files found in {directory}.")

        report_path = options["report"]
        if report_path is None:
            rows = self.process(sources, options)
        else:
            try:
                with report_path.expanduser().open("x", encoding="utf-8") as report:
                    rows = self.process(sources, options)
                    json.dump({"applied": options["apply"], "images": rows}, report, ensure_ascii=False, indent=2)
                    report.write("\n")
            except OSError as exc:
                raise CommandError(f"Could not write report {report_path}: {exc}") from exc

        counts = Counter(row["status"] for row in rows)
        mode = "Import" if options["apply"] else "Preview"
        self.stdout.write(f"{mode} complete. " + ", ".join(f"{status}={count}" for status, count in sorted(counts.items())))
        if counts["error"]:
            raise CommandError(f"{counts['error']} file(s) could not be processed. See the per-file results above.")

    def process(self, sources, options):
        field = Product._meta.get_field("image")
        products = Product.objects.using(router.db_for_write(Product))
        source_counts = Counter(source.stem.casefold() for source in sources)
        by_sku = defaultdict(list)
        skus = list(dict.fromkeys(source.stem for source in sources))
        for offset in range(0, len(skus), 500):
            for product in products.filter(sku__in=skus[offset:offset + 500]):
                by_sku[product.sku].append(product)

        rows = []
        prepared = []
        first_by_hash = {}
        with TemporaryDirectory(prefix="ezy-product-images-") as temporary:
            for index, source in enumerate(sources):
                row = {"file": source.name, "sku": source.stem, "warnings": []}
                rows.append(row)
                try:
                    if source_counts[source.stem.casefold()] > 1:
                        raise ValueError("Multiple filenames match this SKU. Keep one main image per SKU.")
                    matches = by_sku[source.stem]
                    if not matches:
                        raise ValueError("No product has this exact SKU. Check the spelling and capitalisation.")
                    if len(matches) > 1:
                        raise ValueError("Multiple products have this SKU. Resolve the duplicate catalogue records.")

                    product = matches[0]
                    row["previous_image"] = product.image.name
                    if product.image and field.storage.exists(product.image.name):
                        if not options["replace"]:
                            row.update(status="skipped", detail="Product already has a main image.")
                            continue
                    elif product.image:
                        row["warnings"].append("The current image path points to a missing file.")

                    optimised = Path(temporary) / f"{index}.jpg"
                    source_size, output_size = optimise_image(source, optimised)
                    row.update(source_size=source_size, output_size=output_size, output_bytes=optimised.stat().st_size)
                    if min(output_size) < MIN_RECOMMENDED_SIDE:
                        row["warnings"].append(f"The shorter side is under {MIN_RECOMMENDED_SIDE} pixels.")

                    image_hash = hashlib.sha256(optimised.read_bytes()).hexdigest()
                    first = first_by_hash.setdefault(image_hash, row)
                    if first is not row:
                        row["warnings"].append(f"Same optimised image as {first['file']}.")
                        first["warnings"].append(f"Same optimised image as {row['file']}.")
                    row["status"] = "ready"
                    prepared.append((row, product, optimised))
                except Exception as exc:
                    row.update(status="error", detail=str(exc))

            if options["apply"]:
                for row, product, optimised in prepared:
                    try:
                        row.update(status="imported", new_image=write_image(product, field, optimised, products))
                    except Exception as exc:
                        row.update(status="error", detail=str(exc))

            for row in rows:
                self.stdout.write(f"{row['status'].upper()} {row['file']}")
                if "detail" in row:
                    self.stdout.write(f"  {row['detail']}")
                for warning in row["warnings"]:
                    self.stdout.write(f"  Warning: {warning}")
        return rows
