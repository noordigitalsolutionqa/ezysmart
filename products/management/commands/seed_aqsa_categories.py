from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from core.aqsa import GROUPS
from products.models import Category


class Command(BaseCommand):
    help = 'Idempotently create AQSA collections. Never removes existing records.'

    @transaction.atomic
    def handle(self, *args, **options):
        count = 0
        for name, slug, children in GROUPS:
            parent, created = Category.objects.update_or_create(
                slug=slug, defaults={'name': name, 'parent': None, 'is_active': True}
            )
            count += int(created)
            for child in children:
                _, created = Category.objects.update_or_create(
                    slug=slug + '-' + slugify(child),
                    defaults={'name': child, 'parent': parent, 'is_active': True}
                )
                count += int(created)
        self.stdout.write(self.style.SUCCESS(f'AQSA collections ready; {count} created.'))
