from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import Order
from payments.models import PaymentTransaction


class Command(BaseCommand):

    help = "Review ageing unpaid orders without changing them."

    def add_arguments(self, parser):

        parser.add_argument(

            "--hours",

            type=int,

            default=24

        )

    def handle(self, *args, **options):

        hours = max(
            1,
            options["hours"]
        )

        cutoff = (

            timezone.now()

            - timedelta(hours=hours)

        )

        orders = Order.objects.filter(

            payment_method="upi",

            payment_status="unpaid",

            status="pending",

            created_at__lt=cutoff

        ).order_by("created_at")

        self.stdout.write(

            f"\nUnpaid UPI orders older than {hours} hours"

        )

        self.stdout.write("-" * 50)

        for order in orders:

            pending_reference = (

                PaymentTransaction.objects.filter(

                    order=order,

                    status="pending"

                ).exists()

            )

            age = (

                timezone.now() - order.created_at

            ).total_seconds() / 3600

            self.stdout.write(

                f"{order.order_number} | "

                f"Rs.{order.total} | "

                f"{age:.1f} hours | "

                f"Pending reference: {pending_reference}"

            )

        self.stdout.write(

            f"\nTotal ageing orders: {orders.count()}"

        )

        self.stdout.write(

            "Read-only audit completed."

        )

        self.stdout.write(

            "No orders cancelled and no stock modified."

        )

