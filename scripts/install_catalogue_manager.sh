#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

umask 077

echo "========================================"
echo " EZY SMART SHOP"
echo " ADVANCED CATALOGUE MANAGEMENT"
echo "========================================"

python manage.py check
python manage.py test

BACKUP="backups/catalogue-manager-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r products "$BACKUP/"

mkdir -p products/management/commands
mkdir -p docs/catalogue
mkdir -p "$HOME/ezy-catalogue"

touch products/management/__init__.py
touch products/management/commands/__init__.py

echo "Backup: $BACKUP"

# ========================================
# CATALOGUE IMPORT ENGINE
# ========================================

cat > products/catalogue_import.py <<'PY'
import csv
import re

from decimal import Decimal, InvalidOperation
from uuid import uuid4

from django.db import transaction
from django.utils.text import slugify

from products.models import (
    Product,
    Category,
    Brand
)


FIELDS = [

    "sku",
    "name",
    "category",
    "brand",
    "short_description",
    "description",
    "price",
    "mrp",
    "cost_price",
    "stock",
    "is_active",
    "is_featured",
    "is_new_arrival"

]


def parse_boolean(value):

    value = str(value).strip().lower()

    if value in ("1","true","yes"):

        return True

    if value in ("0","false","no",""):

        return False

    raise ValueError(
        "Invalid boolean value."
    )


def parse_money(value, field, optional=False):

    value = str(value or "").strip()

    if not value and optional:

        return None

    try:

        amount = Decimal(value)

    except InvalidOperation:

        raise ValueError(
            f"Invalid {field}."
        )

    if not amount.is_finite():

        raise ValueError(
            f"Invalid {field}."
        )

    if amount < 0:

        raise ValueError(
            f"{field} cannot be negative."
        )

    if amount > Decimal("9999999999.99"):

        raise ValueError(
            f"{field} exceeds maximum value."
        )

    if amount != amount.quantize(
        Decimal("0.01")
    ):

        raise ValueError(
            f"{field} allows two decimal places."
        )

    return amount


def generate_sku():

    while True:

        sku = "EZY-" + uuid4().hex[:16].upper()

        if not Product.objects.filter(
            sku=sku
        ).exists():

            return sku


def unique_slug(model, name):

    field = model._meta.get_field("slug")

    limit = field.max_length

    base = slugify(name) or "item"

    base = base[:limit]

    candidate = base

    while model.objects.filter(
        slug=candidate
    ).exists():

        suffix = "-" + uuid4().hex[:8]

        candidate = (
            base[:limit-len(suffix)] + suffix
        )

    return candidate


def validate_row(row):

    name = row.get("name","").strip()

    category = row.get("category","").strip()

    brand = row.get("brand","").strip()

    sku = row.get("sku","").strip().upper()

    if not name or len(name) > 250:

        raise ValueError(
            "Product name is required and must be "
            "250 characters or fewer."
        )

    if not category or len(category) > 150:

        raise ValueError(
            "Valid category name is required."
        )

    if len(brand) > Brand._meta.get_field(
        "name"
    ).max_length:

        raise ValueError(
            "Brand name is too long."
        )

    if sku and not re.fullmatch(
        r"[A-Z0-9_-]{1,100}", sku
    ):

        raise ValueError(
            "Invalid SKU format."
        )

    price = parse_money(
        row.get("price"),
        "price"
    )

    if price <= 0:

        raise ValueError(
            "Selling price must be positive."
        )

    mrp = parse_money(

        row.get("mrp"),

        "MRP",

        optional=True

    )

    if mrp is not None and mrp < price:

        raise ValueError(
            "MRP cannot be below selling price."
        )

    cost_price = parse_money(

        row.get("cost_price") or "0",

        "cost price"

    )

    stock_text = str(
        row.get("stock") or "0"
    ).strip()

    if not re.fullmatch(
        r"[0-9]{1,9}", stock_text
    ):

        raise ValueError(
            "Stock must be a non-negative integer."
        )

    stock = int(stock_text)

    short_description = row.get(
        "short_description",""
    ).strip()

    if len(short_description) > 500:

        raise ValueError(
            "Short description exceeds 500 characters."
        )

    description = row.get(
        "description",""
    ).strip()

    return {

        "sku": sku,

        "name": name,

        "category_name": category,

        "brand_name": brand,

        "short_description": short_description,

        "description": description,

        "price": price,

        "mrp": mrp,

        "cost_price": cost_price,

        "stock": stock,

        "is_active": parse_boolean(
            row.get("is_active","")
        ),

        "is_featured": parse_boolean(
            row.get("is_featured","")
        ),

        "is_new_arrival": parse_boolean(
            row.get("is_new_arrival","")
        )

    }


def read_catalogue(path):

    if path.stat().st_size > 10 * 1024 * 1024:

        raise ValueError(
            "CSV exceeds 10 MB."
        )

    rows = []
    errors = []
    seen_skus = set()
    seen_names = set()

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as handle:

        reader = csv.DictReader(handle)

        if not reader.fieldnames:

            raise ValueError(
                "CSV header is missing."
            )

        if len(reader.fieldnames) != len(
            set(reader.fieldnames)
        ):

            raise ValueError(
                "Duplicate CSV columns."
            )

        missing = set(FIELDS) - set(
            reader.fieldnames
        )

        if missing:

            raise ValueError(

                "Missing columns: "

                + ", ".join(sorted(missing))

            )

        for number, row in enumerate(
            reader, start=2
        ):

            if number > 5001:

                raise ValueError(
                    "Maximum 5,000 products per import."
                )

            try:

                if None in row or any(
                    value is None
                    for value in row.values()
                ):

                    raise ValueError(
                        "Malformed CSV row."
                    )

                data = validate_row(row)

                sku = data["sku"]

                name_key = data["name"].casefold()

                if sku and sku in seen_skus:

                    raise ValueError(
                        "Duplicate SKU in CSV."
                    )

                if name_key in seen_names:

                    raise ValueError(
                        "Duplicate product name in CSV."
                    )

                if sku:

                    seen_skus.add(sku)

                seen_names.add(name_key)

                rows.append({

                    "line": number,

                    "data": data

                })

            except ValueError as error:

                errors.append({

                    "line": number,

                    "error": str(error)

                })

    return rows, errors


def existing_product(data):

    sku = data["sku"]

    if sku:

        return Product.objects.filter(
            sku=sku
        ).first()

    return None


def preview_catalogue(rows):

    results = []

    for row in rows:

        data = row["data"]

        product = existing_product(data)

        errors = []

        names = Product.objects.filter(
            name__iexact=data["name"]
        )

        if product:

            names = names.exclude(pk=product.pk)

        if names.exists():

            errors.append(
                "Product name already belongs to another SKU."
            )

        if product and product.stock != data["stock"]:

            errors.append(
                "Existing stock cannot be changed by CSV. "
                "Use inventory adjustment."
            )

        if product and product.variants.exists():

            errors.append(
                "Variant products require separate review."
            )

        if not product and data["stock"] != 0:

            errors.append(
                "New products must start with zero stock. "
                "Use procurement or inventory adjustment."
            )

        if data["is_active"]:

            if not product or not product.image:

                errors.append(
                    "Products without photographs "
                    "must remain inactive."
                )

            elif not product.image.storage.exists(
                product.image.name
            ):

                errors.append(
                    "Product photograph file is missing."
                )

            if data["sku"].startswith("EZY-DEMO-"):

                errors.append(
                    "Demo products cannot be activated by import."
                )

        results.append({

            "line": row["line"],

            "sku": data["sku"] or "AUTO",

            "name": data["name"],

            "action": "UPDATE" if product else "CREATE",

            "errors": errors

        })

    return results


@transaction.atomic
def apply_catalogue(rows):

    created = 0
    updated = 0

    results = preview_catalogue(rows)

    if any(row["errors"] for row in results):

        raise ValueError(
            "Catalogue validation failed."
        )

    for row in rows:

        data = row["data"].copy()

        category_name = data.pop("category_name")

        brand_name = data.pop("brand_name")

        category = Category.objects.filter(

            name__iexact=category_name

        ).first()

        if category is None:

            category = Category(

                name=category_name,

                slug=unique_slug(
                    Category,category_name
                ),

                is_active=False

            )

            category.full_clean()
            category.save()

        brand = None

        if brand_name:

            brand = Brand.objects.filter(

                name__iexact=brand_name

            ).first()

            if brand is None:

                brand = Brand(

                    name=brand_name,

                    slug=unique_slug(
                        Brand,brand_name
                    ),

                    is_active=False

                )

                brand.full_clean()
                brand.save()

        sku = data.pop("sku")

        stock = data.pop("stock")

        product = None

        if sku:

            product = Product.objects.select_for_update().filter(
                sku=sku
            ).first()

        if product:

            if product.stock != stock:

                raise ValueError(
                    "Stock changed during import. Retry preview."
                )

            if product.variants.exists():

                raise ValueError(
                    "Variant product requires separate review."
                )

            for field,value in data.items():

                setattr(product,field,value)

            product.category = category
            product.brand = brand

            product.full_clean()
            product.save()

            updated += 1

        else:

            if stock != 0 or data["is_active"]:

                raise ValueError(
                    "New products must be inactive "
                    "with zero initial stock."
                )

            product = Product(

                sku=sku or generate_sku(),

                slug=unique_slug(
                    Product,data["name"]
                ),

                category=category,

                brand=brand,

                stock=0,

                **data

            )

            product.full_clean()
            product.save()

            created += 1

    return {

        "created": created,

        "updated": updated

    }

PY

# ========================================
# IMPORT MANAGEMENT COMMAND
# ========================================

cat > products/management/commands/import_catalogue.py <<'PY'
import json

from pathlib import Path

from django.core.management.base import (
    BaseCommand,
    CommandError
)

from products.catalogue_import import (

    read_catalogue,

    preview_catalogue,

    apply_catalogue

)


class Command(BaseCommand):

    help = "Preview or import a product catalogue CSV."

    def add_arguments(self, parser):

        parser.add_argument("file")

        parser.add_argument(

            "--apply",

            action="store_true"

        )

    def handle(self, *args, **options):

        path = Path(
            options["file"]
        ).expanduser()

        if not path.is_file():

            raise CommandError(
                "CSV file not found."
            )

        try:

            rows, errors = read_catalogue(path)

            results = preview_catalogue(rows)

        except (ValueError,OSError) as error:

            raise CommandError(str(error))

        for result in results:

            self.stdout.write(

                f'{result["action"]} | '

                f'{result["sku"]} | '

                f'{result["name"]}'

            )

            for error in result["errors"]:

                self.stdout.write(

                    self.style.ERROR(
                        f"  ERROR: {error}"
                    )

                )

        for error in errors:

            self.stdout.write(

                self.style.ERROR(

                    f'Line {error["line"]}: '

                    f'{error["error"]}'

                )

            )

        report = {

            "rows": len(rows),

            "validation_errors": errors,

            "products": results,

            "applied": False

        }

        destination = Path(
            "docs/catalogue/import_report.json"
        )

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        destination.write_text(

            json.dumps(report,indent=2)

        )

        if errors or any(
            row["errors"] for row in results
        ):

            raise CommandError(
                "Validation failed. No products imported."
            )

        if not options["apply"]:

            self.stdout.write(

                self.style.WARNING(
                    "PREVIEW ONLY — NO DATABASE CHANGES"
                )

            )

            return

        try:

            summary = apply_catalogue(rows)

        except Exception as error:

            raise CommandError(

                f"Import rolled back: {error}"

            )

        report["applied"] = True

        report["summary"] = summary

        destination.write_text(

            json.dumps(report,indent=2)

        )

        self.stdout.write(

            self.style.SUCCESS(

                f'Created: {summary["created"]} | '

                f'Updated: {summary["updated"]}'

            )

        )

PY

# ========================================
# CATALOGUE EXPORT COMMAND
# ========================================

cat > products/management/commands/export_catalogue.py <<'PY'
import csv

from pathlib import Path

from django.core.management.base import BaseCommand

from products.models import Product
from products.catalogue_import import FIELDS


def spreadsheet_safe(value):

    text = str(value)

    if text.lstrip().startswith(
        ("=","+","-","@")
    ):

        return "'" + text

    return text


class Command(BaseCommand):

    help = "Export products to an Excel-compatible CSV."

    def add_arguments(self, parser):

        parser.add_argument(

            "--file",

            default=str(

                Path.home()

                / "ezy-catalogue"

                / "products-export.csv"

            )

        )

    def handle(self, *args, **options):

        path = Path(
            options["file"]
        ).expanduser()

        path.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        products = Product.objects.select_related(

            "category",

            "brand"

        ).order_by("sku")

        with path.open(

            "w",

            encoding="utf-8-sig",

            newline=""

        ) as handle:

            writer = csv.writer(handle)

            writer.writerow(FIELDS)

            for product in products:

                writer.writerow([

                    spreadsheet_safe(product.sku),

                    spreadsheet_safe(product.name),

                    spreadsheet_safe(product.category.name),

                    spreadsheet_safe(
                        product.brand.name
                        if product.brand else ""
                    ),

                    spreadsheet_safe(
                        product.short_description
                    ),

                    spreadsheet_safe(
                        product.description
                    ),

                    product.price,

                    product.mrp
                    if product.mrp is not None else "",

                    product.cost_price,

                    product.stock,

                    int(product.is_active),

                    int(product.is_featured),

                    int(product.is_new_arrival)

                ])

        self.stdout.write(

            self.style.SUCCESS(

                f"Exported {products.count()} products."

            )

        )

        self.stdout.write(
            f"File: {path}"
        )

PY

# ========================================
# DEMO PRODUCT MANAGEMENT
# ========================================

cat > products/management/commands/manage_demo_catalogue.py <<'PY'
from django.core.management.base import BaseCommand
from django.db import transaction

from products.models import Product


class Command(BaseCommand):

    help = "Preview or deactivate demonstration products."

    def add_arguments(self, parser):

        parser.add_argument(

            "--deactivate",

            action="store_true"

        )

    def handle(self, *args, **options):

        products = Product.objects.filter(

            sku__startswith="EZY-DEMO-",

            is_active=True

        )

        self.stdout.write(

            f"Active demo products: {products.count()}"

        )

        if not options["deactivate"]:

            self.stdout.write(

                "Preview only. No products modified."

            )

            return

        with transaction.atomic():

            updated = products.update(

                is_active=False,

                is_featured=False,

                is_new_arrival=False

            )

        self.stdout.write(

            self.style.SUCCESS(

                f"Deactivated {updated} demo products."

            )

        )

        self.stdout.write(

            "Products, stock and order history retained."

        )

PY

# ========================================
# CREATE SAMPLE IMPORT FILE
# ========================================

python - <<'PY'
import csv

from pathlib import Path

folder = Path.home() / "ezy-catalogue"

folder.mkdir(exist_ok=True)

path = folder / "product-import-template.csv"

if not path.exists():

    with path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as handle:

        writer = csv.writer(handle)

        writer.writerow([

            "sku",
            "name",
            "category",
            "brand",
            "short_description",
            "description",
            "price",
            "mrp",
            "cost_price",
            "stock",
            "is_active",
            "is_featured",
            "is_new_arrival"

        ])

        writer.writerow([

            "",
            "Example Cotton Kurti",
            "Kurtis",
            "",
            "Example description",
            "Replace with actual product information",
            "599.00",
            "899.00",
            "350.00",
            "0",
            "0",
            "0",
            "0"

        ])

    print("Sample catalogue created:",path)

else:

    print("Existing import template preserved.")

PY

# ========================================
# AUTOMATED TESTS
# ========================================

cat > products/test_catalogue_import.py <<'PY'
from django.test import TestCase

from products.models import Product

from products.catalogue_import import (

    validate_row,

    apply_catalogue,

    preview_catalogue,

    generate_sku

)


class CatalogueImportTests(TestCase):

    def row(self, **kwargs):

        data = {

            "sku": "CATALOGUE-TEST-001",

            "name": "Catalogue Test Kurti",

            "category": "Test Kurtis",

            "brand": "",

            "short_description": "Test",

            "description": "Test description",

            "price": "499.00",

            "mrp": "699.00",

            "cost_price": "250.00",

            "stock": "0",

            "is_active": "0",

            "is_featured": "0",

            "is_new_arrival": "0"

        }

        data.update(kwargs)

        return {

            "line": 2,

            "data": validate_row(data)

        }

    def test_valid_product_import(self):

        result = apply_catalogue(
            [self.row()]
        )

        self.assertEqual(
            result["created"],1
        )

        self.assertTrue(

            Product.objects.filter(

                sku="CATALOGUE-TEST-001"

            ).exists()

        )

    def test_invalid_price(self):

        with self.assertRaises(ValueError):

            self.row(price="-50")

    def test_invalid_mrp(self):

        with self.assertRaises(ValueError):

            self.row(mrp="100")

    def test_invalid_stock(self):

        with self.assertRaises(ValueError):

            self.row(stock="-1")

    def test_automatic_sku(self):

        sku = generate_sku()

        self.assertTrue(
            sku.startswith("EZY-")
        )

    def test_preview_no_database_changes(self):

        preview_catalogue(
            [self.row()]
        )

        self.assertFalse(

            Product.objects.filter(

                sku="CATALOGUE-TEST-001"

            ).exists()

        )

    def test_active_product_without_image_blocked(self):

        result = preview_catalogue(

            [self.row(is_active="1")]

        )

        self.assertTrue(
            result[0]["errors"]
        )

    def test_initial_stock_requires_adjustment(self):

        result = preview_catalogue(

            [self.row(stock="10")]

        )

        self.assertTrue(
            result[0]["errors"]
        )

    def test_existing_product_update(self):

        apply_catalogue(
            [self.row()]
        )

        result = apply_catalogue(

            [self.row(price="549.00")]

        )

        self.assertEqual(
            result["updated"],1
        )

    def test_existing_stock_change_blocked(self):

        apply_catalogue(
            [self.row()]
        )

        result = preview_catalogue(

            [self.row(stock="20")]

        )

        self.assertTrue(
            result[0]["errors"]
        )

    def test_new_product_inactive(self):

        apply_catalogue(
            [self.row()]
        )

        product = Product.objects.get(

            sku="CATALOGUE-TEST-001"

        )

        self.assertFalse(
            product.is_active
        )

PY

# ========================================
# VERIFICATION AND ROLLBACK
# ========================================

rollback() {

    echo "Verification failed. Restoring files."

    for FILE in \
        products/catalogue_import.py \
        products/test_catalogue_import.py \
        products/management/commands/import_catalogue.py \
        products/management/commands/export_catalogue.py \
        products/management/commands/manage_demo_catalogue.py
    do

        if [ -f "$BACKUP/$FILE" ]; then

            cp "$BACKUP/$FILE" "$FILE"

        else

            rm -f "$FILE"

        fi

    done

    echo "Backup: $BACKUP"

}

if ! python manage.py check; then

    rollback
    exit 1

fi

if ! python manage.py test products.test_catalogue_import; then

    rollback
    exit 1

fi

if ! python manage.py test; then

    rollback
    exit 1

fi

echo ""
echo "Exporting existing product catalogue..."

python manage.py export_catalogue

echo ""
echo "Reviewing demo catalogue..."

python manage.py manage_demo_catalogue

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " CATALOGUE MANAGEMENT INSTALLED"
echo "========================================"

echo ""
echo "Catalogue folder: $HOME/ezy-catalogue"
echo "Backup: $BACKUP"
echo ""
echo "Existing products preserved."
echo "No sample products imported."
echo "No demo products deactivated."
echo "No inventory modified."
echo "No database migrations applied."

