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

