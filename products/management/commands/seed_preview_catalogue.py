from django.contrib.staticfiles import finders
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from products.demo_catalogue import PREVIEW_PRODUCTS
from products.models import Category, Product


class Command(BaseCommand):
    help = 'Add the four pictured demo listings to the preview catalogue.'

    @transaction.atomic
    def handle(self, *args, **options):
        for item in PREVIEW_PRODUCTS:
            if not finders.find(item['photo']):
                raise CommandError(f"Missing demo photo {item['photo']}.")

        created = 0
        for item in PREVIEW_PRODUCTS:
            category_slug, category_name = item['category']
            category, _ = Category.objects.get_or_create(
                slug=category_slug, defaults={'name': category_name}
            )
            if not category.is_active:
                raise CommandError(f"The {category.name} category is inactive.")

            product, added = Product.objects.get_or_create(
                sku=item['sku'],
                defaults={
                    'slug': item['slug'],
                    'name': item['name'],
                    'category': category,
                    'short_description': item['description'],
                    'description': f"{item['description']} This demo listing is for preview only.",
                    'price': item['price'],
                    'stock': 0,
                    'is_active': True,
                    'is_featured': True,
                    'is_new_arrival': True,
                },
            )
            if product.slug != item['slug']:
                raise CommandError(f"Demo SKU {item['sku']} already belongs to a different product.")
            created += added

        self.stdout.write(self.style.SUCCESS(f'Preview catalogue ready. Added {created} demo products.'))
