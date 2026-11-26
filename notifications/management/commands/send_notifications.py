from django.core.management.base import BaseCommand
from django.utils import timezone

from notifications.models import Notification
from notifications.services import send_notification


class Command(BaseCommand):

    help = 'Process pending EZY email notifications'

    def add_arguments(self, parser):

        parser.add_argument(
            '--limit',
            type=int,
            default=50
        )

    def handle(self, *args, **options):

        limit = max(1, min(options['limit'], 500))

        ids = list(
            Notification.objects.filter(
                status='pending',
                channel='email',
                scheduled_at__lte=timezone.now(),
                attempts__lt=3
            ).order_by(
                'scheduled_at', 'pk'
            ).values_list(
                'pk', flat=True
            )[:limit]
        )

        sent = 0

        for notification_id in ids:

            if send_notification(notification_id):
                sent += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Processed: {len(ids)} | Accepted by backend: {sent}'
            )
        )
