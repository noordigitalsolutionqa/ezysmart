from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import Order
from notifications.services import queue_order_notification


class Command(BaseCommand):

    help = 'Reconcile recent payment notifications'

    def handle(self, *args, **options):

        cutoff = timezone.now() - timedelta(hours=24)

        orders = Order.objects.filter(
            updated_at__gte=cutoff,
            payment_status__in=['paid', 'refunded']
        )

        count = 0

        for order in orders.iterator():

            event = (
                'payment_confirmed'
                if order.payment_status == 'paid'
                else 'refund_confirmed'
            )

            result = queue_order_notification(
                order,
                event
            )

            if result:
                count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Notification records checked: {count}'
            )
        )
