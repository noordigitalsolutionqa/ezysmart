"""Safe product samples: zero stock, so they cannot be purchased."""
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from products.models import Category, Product


SAMPLES = (
    ('Signature Black Abaya', 'aqsa-abayas-pardhas-classic-black', 2490, 'A fluid black abaya with a timeless, refined silhouette.'),
    ('Dubai Front-Open Abaya', 'aqsa-abayas-pardhas-dubai-abayas', 3190, 'A graceful front-open design for versatile styling.'),
    ('Embroidered Occasion Abaya', 'aqsa-abayas-pardhas-embroidered', 4290, 'An occasion-ready piece with understated embroidery.'),
    ('Ivory Modest Dress', 'aqsa-women-modest-dresses', 2690, 'An easy, flowing shape with soft contemporary lines.'),
    ('Everyday Co-ord Set', 'aqsa-women-co-ord-sets', 2890, 'A refined two-piece modest matching set.'),
    ('Sage Longline Tunic', 'aqsa-women-tunics', 1690, 'A relaxed silhouette designed for versatile everyday wear.'),
    ('Classic Irani Kaftan', 'aqsa-kaftans-irani-kaftans', 2790, 'Effortlessly draped, with an elegant longline look.'),
    ('Chiffon Everyday Hijab', 'aqsa-hijabs-chiffon', 490, 'A lightweight accessory for everyday styling.'),
    ('Soft Jersey Hijab', 'aqsa-hijabs-jersey', 590, 'Comfort-focused modest styling in an easy fabric.'),
    ('Instant Hijab', 'aqsa-hijabs-instant-hijabs', 650, 'Easy styling for everyday routines.'),
    ('Men’s Classic Thobe', 'aqsa-men-thobes', 2190, 'A clean-lined classic modest menswear essential.'),
    ('Farsi Kurta Set', 'aqsa-men-farsi-kurta-sets', 2590, 'A traditional silhouette with a tailored modern feel.'),
    ('Boys’ Festive Thobe', 'aqsa-kids-boys-thobes', 1290, 'A thoughtful festive design for younger wearers.'),
    ('Girls’ Everyday Abaya', 'aqsa-kids-girls-abayas', 1490, 'A lightweight modest silhouette for children.'),
    ('Full-Length Prayer Dress', 'aqsa-prayer-wear-prayer-dresses', 1890, 'A comfortable full-coverage style for prayer.'),
    ('Hajj & Umrah Essentials Kit', 'aqsa-hajj-umrah-pilgrimage-essentials', 990, 'A considered essentials edit for travel and worship.'),
    ('Premium Attar Collection', 'aqsa-fragrances-attars', 790, 'An elegant fragrance edit.'),
    ('Classic Prayer Mat', 'aqsa-islamic-lifestyle-prayer-mats', 890, 'A thoughtfully selected prayer-time essential.'),
    ('Hijab Magnet Pair', 'aqsa-accessories-hijab-magnets', 390, 'A simple accessory for practical hijab styling.'),
    ('Luxury Bridal Abaya', 'aqsa-luxury-collection-bridal-abayas', 6990, 'An elevated silhouette envisioned for special moments.'),
)


class Command(BaseCommand):
    help = 'Seed design-only AQSA sample catalogue (no stock; never intended for sale).'

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.AQSA_DEMO_MODE:
            raise CommandError('Set AQSA_DEMO_MODE=yes to seed illustrative products.')
        created = 0
        for index, (name, slug, price, description) in enumerate(SAMPLES, start=1):
            category = Category.objects.get(slug=slug)
            _, new = Product.objects.update_or_create(
                sku=f'AQSA-SAMPLE-{index:03d}',
                defaults={
                    'name': name,
                    'slug': f'aqsa-sample-{index:03d}',
                    'category': category,
                    'description': description + ' Illustration and price are design samples, not a real product listing.',
                    'short_description': description,
                    'price': Decimal(price),
                    'mrp': None,
                    'stock': 0,
                    'is_active': True,
                    'is_featured': index <= 8,
                    'is_new_arrival': index <= 10,
                },
            )
            created += int(new)
        self.stdout.write(self.style.SUCCESS(f'AQSA demo samples ready; {created} added.'))
