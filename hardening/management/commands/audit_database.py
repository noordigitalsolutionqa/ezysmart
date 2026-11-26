from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):

    help = 'Inspect database tables and indexes'

    def handle(self, *args, **options):

        self.stdout.write(
            f'Database engine: {connection.vendor}'
        )

        with connection.cursor() as cursor:

            tables = connection.introspection.table_names()

            self.stdout.write(
                f'Total tables: {len(tables)}'
            )

            for table in tables:

                if not table.startswith((
                    'products_',
                    'orders_',
                    'inventory_',
                    'payments_',
                    'seo_'
                )):
                    continue

                constraints = (
                    connection.introspection.get_constraints(
                        cursor,
                        table
                    )
                )

                indexes = [
                    name
                    for name, details in constraints.items()
                    if details.get('index')
                ]

                self.stdout.write(
                    f'{table}: {len(indexes)} indexes'
                )

            if connection.vendor == 'sqlite':

                cursor.execute(
                    'PRAGMA integrity_check'
                )

                self.stdout.write(
                    f'Integrity: {cursor.fetchone()[0]}'
                )
