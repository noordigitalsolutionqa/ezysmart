from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from seo.models import DailyTraffic, ProductTraffic


class Command(BaseCommand):

    help = 'Remove old aggregated traffic records'

    def add_arguments(self, parser):

        parser.add_argument(
            '--days',
            type=int,
            default=180
        )

        parser.add_argument(
            '--apply',
            action='store_true'
        )

    def handle(self, *args, **options):

        days = max(30, options['days'])

        cutoff = timezone.localdate() - timedelta(
            days=days
        )

        daily = DailyTraffic.objects.filter(
            date__lt=cutoff
        )

        products = ProductTraffic.objects.filter(
            date__lt=cutoff
        )

        self.stdout.write(
            f'Daily records: {daily.count()}'
        )

        self.stdout.write(
            f'Product records: {products.count()}'
        )

        if options['apply']:

            daily.delete()
            products.delete()

            self.stdout.write(
                self.style.SUCCESS(
                    'Old traffic records removed.'
                )
            )

        else:

            self.stdout.write(
                'Preview only. Use --apply to delete.'
            )
