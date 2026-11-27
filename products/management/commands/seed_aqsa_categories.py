from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from core.aqsa import GROUPS
from products.models import Category

class Command(BaseCommand):
    help = "Create AQSA collections without deleting existing inventory."

    @transaction.atomic
    def handle(self, *args, **options):
        for name, slug, children in GROUPS:
            parent, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            for child in children:
                Category.objects.get_or_create(slug=slug + "-" + slugify(child), defaults={"name": child, "parent": parent})
        self.stdout.write(self.style.SUCCESS("AQSA categories ready."))
