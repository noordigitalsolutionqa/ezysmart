from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from discovery.models import SearchLog


class Command(BaseCommand):

    help = 'Preview or remove expired search records'

    def add_arguments(self, parser):

        parser.add_argument(
            '--days',
            type=int,
            default=30
        )

        parser.add_argument(
            '--apply',
            action='store_true'
        )

    def handle(self, *args, **options):

        cutoff = timezone.now() - timedelta(
            days=max(1, options['days'])
        )

        records = SearchLog.objects.filter(
            created_at__lt=cutoff
        )

        self.stdout.write(
            f'Expired records: {records.count()}'
        )

        if options['apply']:

            records.delete()

            self.stdout.write(
                self.style.SUCCESS(
                    'Expired search records removed.'
                )
            )

        else:

            self.stdout.write(
                'Preview only. No records deleted.'
            )
