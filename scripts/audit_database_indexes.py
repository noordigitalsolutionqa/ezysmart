import os
import sys
import json

from pathlib import Path

sys.path.insert(
    0,
    str(Path.cwd())
)

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django

django.setup()

from django.db import connection

results = {}

with connection.cursor() as cursor:

    tables = connection.introspection.table_names(
        cursor
    )

    for table in tables:

        if not table.startswith((

            "products_",

            "orders_",

            "inventory_",

            "wishlist_",

            "accounts_",

            "payments_",

            "discovery_",

        )):

            continue

        constraints = (
            connection.introspection.get_constraints(
                cursor,
                table
            )
        )

        indexes = []

        for name, details in constraints.items():

            if (

                details.get("index")

                or details.get("unique")

                or details.get("primary_key")

            ):

                indexes.append({

                    "name": name,

                    "columns":
                        details.get("columns", []),

                    "unique":
                        details.get("unique", False),

                    "primary_key":
                        details.get("primary_key", False),

                })

        results[table] = indexes

        print(

            table,

            ":",

            len(indexes),

            "indexes or unique constraints"

        )

output = Path(
    "docs/performance/database_indexes.json"
)

output.write_text(
    json.dumps(
        results,
        indent=2
    )
)

print("\nReport:", output)

