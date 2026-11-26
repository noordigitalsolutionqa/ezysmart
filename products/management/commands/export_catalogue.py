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

