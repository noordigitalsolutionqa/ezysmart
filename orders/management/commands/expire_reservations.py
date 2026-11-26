import json

from pathlib import Path

from django.core.management.base import (
    BaseCommand,
    CommandError
)

from orders.expiry import expiry_report


class Command(BaseCommand):

    help = "Preview expired unpaid order reservations."

    def add_arguments(self, parser):

        parser.add_argument(

            "--minutes",

            type=int,

            default=30

        )

    def handle(self, *args, **options):

        minutes = options["minutes"]

        if minutes < 30:

            raise CommandError(

                "Minimum reservation duration is 30 minutes."

            )

        report = expiry_report(minutes)

        self.stdout.write(

            "\nEZY SMART SHOP — RESERVATION EXPIRY"

        )

        self.stdout.write("=" * 50)

        self.stdout.write(

            f"Reservation duration: {minutes} minutes"

        )

        for order in report["orders"]:

            self.stdout.write(

                f'{order["order_number"]} | '

                f'Rs.{order["total"]} | '

                f'{order["age_minutes"]} minutes | '

                f'{order["reserved_units"]} reserved units'

            )

        destination = Path(

            "docs/order-expiry/reservation_report.json"

        )

        destination.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        destination.write_text(

            json.dumps(report,indent=2)

        )

        self.stdout.write("\n" + "=" * 50)

        self.stdout.write(

            f'Expiry candidates: '

            f'{report["candidate_orders"]}'

        )

        self.stdout.write(

            f'Protected orders: '

            f'{report["protected_orders"]}'

        )

        self.stdout.write(

            f'Potential recoverable units: '

            f'{report["potential_recoverable_units"]}'

        )

        self.stdout.write(

            f"Report: {destination}"

        )

        self.stdout.write(

            self.style.WARNING(

                "PREVIEW ONLY — PAYMENT VERIFICATION REQUIRED"

            )

        )

        self.stdout.write(

            "No orders cancelled."

        )

        self.stdout.write(

            "No inventory modified."

        )

