import json
import os

from pathlib import Path

from django.core.management.base import (
    BaseCommand,
    CommandError
)

from payments.reconciliation import reconcile_payments


class Command(BaseCommand):

    help = "Audit payment and refund record consistency."

    def add_arguments(self, parser):

        parser.add_argument(

            "--strict",

            action="store_true"

        )

    def handle(self, *args, **options):

        report = reconcile_payments()

        self.stdout.write(

            "\nEZY SMART SHOP — PAYMENT RECONCILIATION"

        )

        self.stdout.write("=" * 50)

        for key,value in report["totals"].items():

            self.stdout.write(

                f"{key}: {value}"

            )

        self.stdout.write("\nISSUES")
        self.stdout.write("-" * 50)

        for issue in report["issues"]:

            message = (

                f'[{issue["severity"]}] '

                f'{issue["code"]} | '

                f'{issue["order_number"] or "General"} | '

                f'{issue["description"]}'

            )

            if issue["severity"] == "CRITICAL":

                self.stdout.write(
                    self.style.ERROR(message)
                )

            else:

                self.stdout.write(
                    self.style.WARNING(message)
                )

        destination = Path(

            "docs/payment-reconciliation/report.json"

        )

        destination.parent.mkdir(

            parents=True,

            exist_ok=True,

            mode=0o700

        )

        temporary = destination.with_suffix(".tmp")

        temporary.write_text(

            json.dumps(report,indent=2)

        )

        os.chmod(temporary,0o600)

        temporary.replace(destination)

        self.stdout.write("\n" + "=" * 50)

        self.stdout.write(

            f'Critical issues: {report["critical_issues"]}'

        )

        self.stdout.write(

            f'Warnings: {report["warnings"]}'

        )

        self.stdout.write(

            f"Report: {destination}"

        )

        self.stdout.write(

            "No payment records modified."

        )

        self.stdout.write(

            "No refunds issued."

        )

        self.stdout.write(

            "Bank settlement verification remains required."

        )

        if (

            options["strict"]

            and report["critical_issues"]

        ):

            raise CommandError(

                "Critical payment inconsistencies detected."

            )

