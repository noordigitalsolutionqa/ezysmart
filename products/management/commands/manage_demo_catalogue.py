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

