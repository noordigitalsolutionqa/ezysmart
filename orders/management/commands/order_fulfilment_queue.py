"""Install as orders/management/commands/order_fulfilment_queue.py."""

import csv
from collections import Counter
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from orders.models import Order


OPEN_STATUSES = ("pending", "confirmed", "processing", "packed")
QUEUES = ("pack", "dispatch", "review")
CSV_COLUMNS = (
    "order_number", "created_at", "status", "payment_method",
    "payment_status", "total", "queue", "reason",
)


def fulfilment_queue(status, method, payment):
    if payment in {"failed", "refunded"}:
        return "review", f"Payment is {payment}."
    if method == "upi" and payment != "paid":
        return "review", "UPI payment is not marked paid."
    if method == "cod" and payment not in {"unpaid", "paid"}:
        return "review", "COD payment status needs review."
    if method not in {"cod", "upi"}:
        return "review", "Payment method needs review."
    if status == "pending":
        return "review", "Order is awaiting confirmation."
    if status == "packed":
        return "dispatch", "Order is packed."
    return "pack", "Order can be picked and packed."


def csv_value(value):
    if value is None:
        return ""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        # Treat values from the database as text in spreadsheet programs.
        return "'" + value
    return value


class Command(BaseCommand):
    help = "List open orders for packing, dispatch, or review without updating them."

    def add_arguments(self, parser):
        parser.add_argument("--queue", choices=("all", *QUEUES), default="all")
        parser.add_argument("--csv", type=Path, help="Export the selected queue to a new CSV file.")

    def handle(self, *args, **options):
        selected_queue = options["queue"]
        output_path = options["csv"]
        orders = (
            Order.objects.filter(status__in=OPEN_STATUSES)
            .order_by("created_at", "pk")
            .values(*CSV_COLUMNS[:6])
        )

        if output_path is None:
            counts = self.list_orders(orders, selected_queue)
        else:
            output_path = output_path.expanduser()
            try:
                with output_path.open("x", encoding="utf-8-sig", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
                    writer.writeheader()
                    counts = self.list_orders(orders, selected_queue, writer)
            except FileExistsError as exc:
                raise CommandError(f"{output_path} already exists. Choose a new CSV filename.") from exc
            except OSError as exc:
                raise CommandError(f"Could not write {output_path}: {exc}") from exc
            self.stdout.write(f"CSV exported to {output_path}")

        total = sum(counts.values())
        if total == 0:
            self.stdout.write("No open orders match this queue.")
        queues = QUEUES if selected_queue == "all" else (selected_queue,)
        self.stdout.write(", ".join(f"{queue}: {counts[queue]}" for queue in queues))

    def list_orders(self, orders, selected_queue, writer=None):
        counts = Counter()
        for order in orders.iterator(chunk_size=1000):
            queue, reason = fulfilment_queue(order["status"], order["payment_method"], order["payment_status"])
            if selected_queue != "all" and selected_queue != queue:
                continue
            counts[queue] += 1
            if writer is None:
                self.stdout.write(f"{queue.upper():8} {order['order_number']}  {reason}")
                continue
            created = order["created_at"]
            if timezone.is_aware(created):
                created = timezone.localtime(created)
            order.update(created_at=created.isoformat(), queue=queue, reason=reason)
            writer.writerow({column: csv_value(order[column]) for column in CSV_COLUMNS})
        return counts
