from django.core.management.base import BaseCommand

from products.models import Product


class Command(BaseCommand):

    help = "Review product and variant inventory consistency."

    def handle(self, *args, **options):

        products = Product.objects.prefetch_related(
            "variants"
        )

        base_stock = 0
        variant_stock = 0
        unavailable = 0
        negative_stock = 0
        inactive_variant_stock = 0

        for product in products:

            variants = list(
                product.variants.all()
            )

            if product.stock < 0:

                negative_stock += 1

            for variant in variants:

                if variant.stock < 0:

                    negative_stock += 1

                if not variant.is_active:

                    inactive_variant_stock += max(

                        0,

                        variant.stock

                    )

            if (

                not product.is_active

                or not product.category.is_active

            ):

                continue

            if variants:

                active_stock = sum(

                    max(0,variant.stock)

                    for variant in variants

                    if variant.is_active

                )

                variant_stock += active_stock

                if active_stock == 0:

                    unavailable += 1

            else:

                base_stock += max(
                    0,product.stock
                )

                if product.stock <= 0:

                    unavailable += 1

        self.stdout.write(

            "\nEZY SMART SHOP — INVENTORY AUDIT"

        )

        self.stdout.write("=" * 50)

        self.stdout.write(

            f"Products reviewed: {products.count()}"

        )

        self.stdout.write(

            f"Active base stock: {base_stock}"

        )

        self.stdout.write(

            f"Active variant stock: {variant_stock}"

        )

        self.stdout.write(

            f"Total sellable units: "

            f"{base_stock + variant_stock}"

        )

        self.stdout.write(

            f"Unavailable active products: {unavailable}"

        )

        self.stdout.write(

            f"Negative stock records: {negative_stock}"

        )

        self.stdout.write(

            f"Inactive variant stock: "

            f"{inactive_variant_stock}"

        )

        self.stdout.write(

            "Read-only inventory audit completed."

        )

