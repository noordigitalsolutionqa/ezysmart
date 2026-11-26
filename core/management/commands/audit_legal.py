from django.core.management.base import (
    BaseCommand,
    CommandError
)

from core.legal_config import (
    business_information,
    missing_business_information
)


class Command(BaseCommand):

    help = "Review business information and policy readiness."

    def add_arguments(self, parser):

        parser.add_argument(
            "--strict",
            action="store_true"
        )

    def handle(self, *args, **options):

        business = business_information()

        missing = missing_business_information()

        self.stdout.write(
            "\nEZY SMART SHOP — LEGAL READINESS"
        )

        self.stdout.write("=" * 45)

        for field in missing:

            self.stdout.write(

                self.style.WARNING(
                    f"[MISSING] {field}"
                )

            )

        approved = business["policies_approved"]

        self.stdout.write(
            f"\nMissing business fields: {len(missing)}"
        )

        self.stdout.write(
            f"Manual policy approval: {approved}"
        )

        if missing or not approved:

            self.stdout.write(

                self.style.WARNING(
                    "LEGAL POLICIES REMAIN IN DRAFT MODE"
                )

            )

            if options["strict"]:

                raise CommandError(
                    "Legal readiness requirements incomplete."
                )

        else:

            self.stdout.write(

                self.style.SUCCESS(
                    "Business configuration checks passed."
                )

            )

        self.stdout.write(
            "This check is not a legal compliance certification."
        )

