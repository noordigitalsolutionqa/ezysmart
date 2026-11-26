"""Install as orders/management/commands/order_packing_slip.py."""

from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.template import Context, Engine
from django.utils import timezone

from orders.models import Order


PACKING_SLIP = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Packing slip {{ order_number }}</title>
  <style>
    @page { size: A4; margin: 16mm; }
    body { margin: 0 auto; padding: 24px; max-width: 52rem; color: #202624;
           font: 1rem/1.5 system-ui, sans-serif; }
    h1 { margin: 0 0 1rem; font-size: 1.8rem; }
    .shop { font-weight: 700; margin: 0 0 .25rem; }
    .order-details { margin: 0 0 1.5rem; }
    dt { display: inline; font-weight: 600; }
    dd { display: inline; margin-left: .4rem; overflow-wrap: anywhere; }
    dd::after { content: ''; display: block; }
    table { width: 100%; border-collapse: collapse; }
    th, td { padding: .65rem .35rem; border-bottom: 1px solid #a4ada8;
             text-align: left; vertical-align: top; overflow-wrap: anywhere; }
    .count { text-align: right; }
    .sku, .options { font-size: .88rem; }
    .sku { font-family: ui-monospace, monospace; }
    .tick { display: inline-block; width: .85rem; height: .85rem; border: 1px solid currentColor; }
    .signoff { margin-top: 2rem; }
    @media print {
      body { padding: 0; max-width: none; }
      thead { display: table-header-group; }
      tr, .signoff { break-inside: avoid; }
    }
  </style>
</head>
<body>
  <header>
    <p class="shop">EZY Smart Shop</p>
    <h1>Packing slip</h1>
    <dl class="order-details">
      <dt>Order</dt><dd>{{ order_number }}</dd>
      <dt>Placed</dt><dd>{{ placed }}</dd>
      <dt>Status</dt><dd>{{ status }}</dd>
    </dl>
  </header>
  <table aria-label="Items to pack">
    <thead>
      <tr><th scope="col">Item / SKU</th><th scope="col">Size / Colour</th>
          <th scope="col" class="count">Qty</th><th scope="col" class="count">Checked</th></tr>
    </thead>
    <tbody>
      {% for item in items %}
      <tr>
        <td>{{ item.name }}<br><span class="sku">{{ item.sku }}</span></td>
        <td class="options">{{ item.options }}</td>
        <td class="count">{{ item.quantity }}</td>
        <td class="count"><span class="tick" aria-hidden="true"></span></td>
      </tr>
      {% endfor %}
      <tr><th colspan="2" scope="row">Total units</th><td class="count">{{ unit_count }}</td><td></td></tr>
    </tbody>
  </table>
  <p class="signoff">Packed by ____________________ &nbsp; Checked by ____________________</p>
</body>
</html>
"""


class Command(BaseCommand):
    help = "View or export a packing slip for one order."

    def add_arguments(self, parser):
        parser.add_argument("order_number", help="Exact order number shown in the fulfilment queue.")
        parser.add_argument("--html", type=Path, help="Save a printable slip to a new HTML file.")

    def handle(self, *args, **options):
        number = options["order_number"]
        try:
            order = Order.objects.get(order_number=number)
        except Order.DoesNotExist as exc:
            raise CommandError(f"Order {number} was not found. Check the order number.") from exc
        except Order.MultipleObjectsReturned as exc:
            raise CommandError(f"Order number {number} matches multiple orders.") from exc

        items = []
        for item in order.items.order_by("pk"):
            item_options = " / ".join(str(value) for value in (item.size, item.color) if value)
            items.append({
                "name": item.product_name,
                "sku": item.sku,
                "options": item_options,
                "quantity": item.quantity,
            })
        if not items:
            raise CommandError(f"Order {order.order_number} has no line items.")

        placed = order.created_at
        if timezone.is_aware(placed):
            placed = timezone.localtime(placed)
        slip = {
            "order_number": order.order_number,
            "placed": placed.strftime("%d %b %Y, %H:%M %Z").strip(),
            "status": order.get_status_display(),
            "items": items,
            "unit_count": sum(item["quantity"] for item in items),
        }

        if options["html"] is None:
            self.stdout.write(f"Packing slip for {slip['order_number']} | {slip['placed']} | {slip['status']}")
            for item in items:
                description = " | ".join(str(value) for value in (item["name"], item["sku"], item["options"]) if value)
                self.stdout.write(f"{item['quantity']} × {description}")
            self.stdout.write(f"Total units: {slip['unit_count']}")
            return

        output_path = options["html"].expanduser()
        rendered = Engine().from_string(PACKING_SLIP).render(Context(slip, use_l10n=False))
        try:
            with output_path.open("x", encoding="utf-8") as output:
                output.write(rendered)
        except FileExistsError as exc:
            raise CommandError(f"{output_path} already exists. Choose a new HTML filename.") from exc
        except OSError as exc:
            raise CommandError(f"Could not write {output_path}: {exc}") from exc
        self.stdout.write(f"Packing slip saved to {output_path}")
