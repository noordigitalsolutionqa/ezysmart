import json

from pathlib import Path

from django.core.management.base import (
    BaseCommand,
    CommandError
)

from core.launch_readiness import (
    evaluate_launch_readiness
)


class Command(BaseCommand):

    help = "Audit commercial launch readiness."

    def add_arguments(self, parser):

        parser.add_argument(

            "--strict",

            action="store_true",

            help="Return failure when launch blockers exist."

        )

    def handle(self, *args, **options):

        report = evaluate_launch_readiness()

        self.stdout.write(
            "\nEZY SMART SHOP — LAUNCH READINESS"
        )

        self.stdout.write("=" * 50)

        for check in report["checks"]:

            message = (

                f'[{check["status"]}] '

                f'{check["name"]}: '

                f'{check["count"]}'

            )

            if check["status"] == "BLOCKER":

                self.stdout.write(
                    self.style.ERROR(message)
                )

            elif check["status"] == "WARNING":

                self.stdout.write(
                    self.style.WARNING(message)
                )

            else:

                self.stdout.write(
                    self.style.SUCCESS(message)
                )

        destination = Path(

            "docs/launch-readiness/report.json"

        )

        destination.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        destination.write_text(

            json.dumps(
                report,
                indent=2
            )

        )

        self.stdout.write("\n" + "=" * 50)

        self.stdout.write(

            f'Active products: {report["active_products"]}'

        )

        self.stdout.write(

            f'Launch blockers: {report["blockers"]}'

        )

        self.stdout.write(

            f'Warnings: {report["warnings"]}'

        )

        self.stdout.write(

            f"Report: {destination}"

        )

        if report["blockers"]:

            self.stdout.write(

                self.style.WARNING(

                    "STORE NOT READY FOR PUBLIC LAUNCH"

                )

            )

            if options["strict"]:

                raise CommandError(

                    "Commercial launch checks failed."

                )

        else:

            self.stdout.write(

                self.style.SUCCESS(

                    "AUTOMATED LAUNCH CHECKS PASSED"

                )

            )

        self.stdout.write(

            "Manual commercial and security approval "

            "is still required."

        )

