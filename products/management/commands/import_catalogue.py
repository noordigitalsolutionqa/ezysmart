import json

from pathlib import Path

from django.core.management.base import (
    BaseCommand,
    CommandError
)

from products.catalogue_import import (

    read_catalogue,

    preview_catalogue,

    apply_catalogue

)


class Command(BaseCommand):

    help = "Preview or import a product catalogue CSV."

    def add_arguments(self, parser):

        parser.add_argument("file")

        parser.add_argument(

            "--apply",

            action="store_true"

        )

    def handle(self, *args, **options):

        path = Path(
            options["file"]
        ).expanduser()

        if not path.is_file():

            raise CommandError(
                "CSV file not found."
            )

        try:

            rows, errors = read_catalogue(path)

            results = preview_catalogue(rows)

        except (ValueError,OSError) as error:

            raise CommandError(str(error))

        for result in results:

            self.stdout.write(

                f'{result["action"]} | '

                f'{result["sku"]} | '

                f'{result["name"]}'

            )

            for error in result["errors"]:

                self.stdout.write(

                    self.style.ERROR(
                        f"  ERROR: {error}"
                    )

                )

        for error in errors:

            self.stdout.write(

                self.style.ERROR(

                    f'Line {error["line"]}: '

                    f'{error["error"]}'

                )

            )

        report = {

            "rows": len(rows),

            "validation_errors": errors,

            "products": results,

            "applied": False

        }

        destination = Path(
            "docs/catalogue/import_report.json"
        )

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        destination.write_text(

            json.dumps(report,indent=2)

        )

        if errors or any(
            row["errors"] for row in results
        ):

            raise CommandError(
                "Validation failed. No products imported."
            )

        if not options["apply"]:

            self.stdout.write(

                self.style.WARNING(
                    "PREVIEW ONLY — NO DATABASE CHANGES"
                )

            )

            return

        try:

            summary = apply_catalogue(rows)

        except Exception as error:

            raise CommandError(

                f"Import rolled back: {error}"

            )

        report["applied"] = True

        report["summary"] = summary

        destination.write_text(

            json.dumps(report,indent=2)

        )

        self.stdout.write(

            self.style.SUCCESS(

                f'Created: {summary["created"]} | '

                f'Updated: {summary["updated"]}'

            )

        )

