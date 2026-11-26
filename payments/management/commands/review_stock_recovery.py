from django.core.management.base import BaseCommand
from django.apps import apps


class Command(BaseCommand):

    help = "Review unpaid reservations before stock recovery."

    def handle(self, *args, **options):

        Order = apps.get_model(
            "orders","Order"
        )

        PaymentTransaction = apps.get_model(
            "payments","PaymentTransaction"
        )

        from datetime import timedelta
        from django.utils import timezone

        cutoff = timezone.now() - timedelta(
            minutes=30
        )

        orders = Order.objects.filter(

            payment_method="upi",

            payment_status="unpaid",

            status="pending",

            created_at__lte=cutoff

        ).prefetch_related("items")

        eligible = 0
        protected = 0
        potential_units = 0

        self.stdout.write(

            "\nEZY SMART SHOP — STOCK RECOVERY REVIEW"

        )

        self.stdout.write("=" * 50)

        for order in orders:

            references = PaymentTransaction.objects.filter(

                order=order

            ).exists()

            units = sum(

                item.quantity

                for item in order.items.all()

            )

            if references:

                protected += 1

                status = "PAYMENT REFERENCE EXISTS"

            else:

                eligible += 1

                potential_units += units

                status = "BANK VERIFICATION REQUIRED"

            self.stdout.write(

                f"{order.order_number} | "

                f"{units} units | {status}"

            )

        self.stdout.write("\n" + "=" * 50)

        self.stdout.write(

            f"Review candidates: {eligible}"

        )

        self.stdout.write(

            f"Protected orders: {protected}"

        )

        self.stdout.write(

            f"Potential recoverable units: {potential_units}"

        )

        self.stdout.write(

            "No stock restored automatically."

        )

        self.stdout.write(

            "Use the existing authorized cancellation "

            "workflow only after confirming non-payment."

        )

