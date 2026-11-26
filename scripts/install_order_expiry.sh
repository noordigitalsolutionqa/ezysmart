#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

echo "========================================"
echo " EZY SMART SHOP"
echo " ORDER RESERVATION EXPIRY"
echo "========================================"

python manage.py check
python manage.py test

BACKUP="backups/order-expiry-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r orders "$BACKUP/"

echo "Backup: $BACKUP"

mkdir -p orders/management/commands
mkdir -p docs/order-expiry

touch orders/management/__init__.py
touch orders/management/commands/__init__.py

# ========================================
# ORDER EXPIRY POLICY
# ========================================

cat > orders/expiry.py <<'PY'
from datetime import timedelta

from django.utils import timezone
from django.db.models import Exists, OuterRef

from orders.models import Order
from payments.models import PaymentTransaction


DEFAULT_EXPIRY_MINUTES = 30


def expiry_candidates(minutes=DEFAULT_EXPIRY_MINUTES):

    minutes = int(minutes)

    if minutes < 30:

        raise ValueError(
            "Reservation expiry must be at least 30 minutes."
        )

    cutoff = timezone.now() - timedelta(
        minutes=minutes
    )

    references = PaymentTransaction.objects.filter(

        order_id=OuterRef("pk")

    )

    return Order.objects.filter(

        payment_method="upi",

        payment_status="unpaid",

        status="pending",

        created_at__lte=cutoff

    ).annotate(

        has_payment_reference=Exists(references)

    ).filter(

        has_payment_reference=False

    ).order_by("created_at")


def protected_orders(minutes=DEFAULT_EXPIRY_MINUTES):

    cutoff = timezone.now() - timedelta(
        minutes=max(30,int(minutes))
    )

    references = PaymentTransaction.objects.filter(

        order_id=OuterRef("pk")

    )

    return Order.objects.filter(

        payment_method="upi",

        payment_status="unpaid",

        status="pending",

        created_at__lte=cutoff

    ).annotate(

        has_payment_reference=Exists(references)

    ).filter(

        has_payment_reference=True

    )


def expiry_report(minutes=DEFAULT_EXPIRY_MINUTES):

    candidates = expiry_candidates(minutes)

    rows = []

    for order in candidates.prefetch_related("items"):

        age = (

            timezone.now() - order.created_at

        ).total_seconds() / 60

        items = [

            {

                "product_id": item.product_id,

                "variant_id": item.variant_id,

                "sku": item.sku,

                "quantity": item.quantity

            }

            for item in order.items.all()

        ]

        rows.append({

            "order_number": order.order_number,

            "age_minutes": round(age,1),

            "total": str(order.total),

            "reserved_units": sum(

                item["quantity"]

                for item in items

            ),

            "items": items,

            "payment_status": order.payment_status,

            "review_required": True

        })

    return {

        "generated_at": timezone.now().isoformat(),

        "expiry_minutes": minutes,

        "candidate_orders": len(rows),

        "protected_orders":
            protected_orders(minutes).count(),

        "potential_recoverable_units": sum(

            row["reserved_units"]

            for row in rows

        ),

        "orders": rows,

        "automatic_cancellation_enabled": False

    }

PY

# ========================================
# RESERVATION EXPIRY MANAGEMENT COMMAND
# ========================================

cat > orders/management/commands/expire_reservations.py <<'PY'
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

PY

# ========================================
# INVENTORY CONSISTENCY AUDIT
# ========================================

cat > orders/management/commands/audit_inventory.py <<'PY'
from django.core.management.base import BaseCommand

from products.models import Product


class Command(BaseCommand):

    help = "Review product and variant inventory consistency."

    def handle(self, *args, **options):

        products = Product.objects.prefetch_related(
            "variants"
        )

        base_stock = 0
        variant_stock = 0
        unavailable = 0
        negative_stock = 0
        inactive_variant_stock = 0

        for product in products:

            variants = list(
                product.variants.all()
            )

            if product.stock < 0:

                negative_stock += 1

            for variant in variants:

                if variant.stock < 0:

                    negative_stock += 1

                if not variant.is_active:

                    inactive_variant_stock += max(

                        0,

                        variant.stock

                    )

            if (

                not product.is_active

                or not product.category.is_active

            ):

                continue

            if variants:

                active_stock = sum(

                    max(0,variant.stock)

                    for variant in variants

                    if variant.is_active

                )

                variant_stock += active_stock

                if active_stock == 0:

                    unavailable += 1

            else:

                base_stock += max(
                    0,product.stock
                )

                if product.stock <= 0:

                    unavailable += 1

        self.stdout.write(

            "\nEZY SMART SHOP — INVENTORY AUDIT"

        )

        self.stdout.write("=" * 50)

        self.stdout.write(

            f"Products reviewed: {products.count()}"

        )

        self.stdout.write(

            f"Active base stock: {base_stock}"

        )

        self.stdout.write(

            f"Active variant stock: {variant_stock}"

        )

        self.stdout.write(

            f"Total sellable units: "

            f"{base_stock + variant_stock}"

        )

        self.stdout.write(

            f"Unavailable active products: {unavailable}"

        )

        self.stdout.write(

            f"Negative stock records: {negative_stock}"

        )

        self.stdout.write(

            f"Inactive variant stock: "

            f"{inactive_variant_stock}"

        )

        self.stdout.write(

            "Read-only inventory audit completed."

        )

PY

# ========================================
# REGRESSION TESTS
# ========================================

cat > orders/test_expiry.py <<'PY'
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from orders.models import Order
from payments.models import PaymentTransaction

from orders.expiry import (
    expiry_candidates,
    protected_orders,
    expiry_report
)


class ReservationExpiryTests(TestCase):

    def setUp(self):

        self.user = get_user_model().objects.create_user(

            username="expiry-test-customer",

            password="TestPassword-Expiry-123"

        )

    def create_order(self, age=60, **kwargs):

        values = {

            "user": self.user,

            "checkout_token": uuid4(),

            "full_name": "Expiry Test Customer",

            "email": "expiry@example.com",

            "phone": "9876543210",

            "subtotal": Decimal("499.00"),

            "shipping_charge": Decimal("0.00"),

            "discount": Decimal("0.00"),

            "total": Decimal("499.00"),

            "payment_method": "upi",

            "payment_status": "unpaid",

            "status": "pending"

        }

        values.update(kwargs)

        order = Order.objects.create(**values)

        Order.objects.filter(pk=order.pk).update(

            created_at=timezone.now() - timedelta(
                minutes=age
            )

        )

        order.refresh_from_db()

        return order

    def test_old_unpaid_upi_candidate(self):

        order = self.create_order(age=60)

        self.assertIn(

            order,

            expiry_candidates(30)

        )

    def test_recent_order_protected(self):

        order = self.create_order(age=5)

        self.assertNotIn(

            order,

            expiry_candidates(30)

        )

    def test_cod_order_protected(self):

        order = self.create_order(

            payment_method="cod"

        )

        self.assertNotIn(

            order,

            expiry_candidates(30)

        )

    def test_paid_order_protected(self):

        order = self.create_order(

            payment_status="paid"

        )

        self.assertNotIn(

            order,

            expiry_candidates(30)

        )

    def test_processing_order_protected(self):

        order = self.create_order(

            status="processing"

        )

        self.assertNotIn(

            order,

            expiry_candidates(30)

        )

    def test_cancelled_order_ignored(self):

        order = self.create_order(

            status="cancelled"

        )

        self.assertNotIn(

            order,

            expiry_candidates(30)

        )

    def test_payment_reference_protected(self):

        order = self.create_order()

        PaymentTransaction.objects.create(

            order=order,

            method="upi",

            amount=order.total,

            reference="EXPIRYTEST123456",

            status="pending"

        )

        self.assertNotIn(

            order,

            expiry_candidates(30)

        )

        self.assertIn(

            order,

            protected_orders(30)

        )

    def test_preview_does_not_cancel(self):

        order = self.create_order()

        report = expiry_report(30)

        self.assertEqual(

            report["candidate_orders"],

            1

        )

        order.refresh_from_db()

        self.assertEqual(

            order.status,

            "pending"

        )

    def test_minimum_expiry_duration(self):

        with self.assertRaises(ValueError):

            expiry_candidates(5)

    def test_command_invalid_duration(self):

        with self.assertRaises(CommandError):

            call_command(

                "expire_reservations",

                "--minutes",

                "5",

                stdout=StringIO()

            )

PY

# ========================================
# VERIFICATION AND ROLLBACK
# ========================================

rollback() {

    echo ""
    echo "Verification failed. Restoring previous files."

    for FILE in \
        orders/expiry.py \
        orders/test_expiry.py \
        orders/management/commands/expire_reservations.py \
        orders/management/commands/audit_inventory.py
    do

        if [ -f "$BACKUP/$FILE" ]; then

            cp "$BACKUP/$FILE" "$FILE"

        else

            rm -f "$FILE"

        fi

    done

    echo "Previous configuration restored."
    echo "Backup: $BACKUP"

}

if ! python manage.py check; then

    rollback
    exit 1

fi

if ! python manage.py test orders.test_expiry; then

    rollback
    exit 1

fi

if ! python manage.py test; then

    rollback
    exit 1

fi

echo ""
echo "Running reservation expiry preview..."

python manage.py expire_reservations --minutes 30

echo ""
echo "Running inventory consistency audit..."

python manage.py audit_inventory

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " RESERVATION EXPIRY PREVIEW INSTALLED"
echo "========================================"

echo ""
echo "Backup: $BACKUP"
echo "Report: docs/order-expiry/reservation_report.json"
echo ""
echo "Automatic cancellation: DISABLED"
echo "Inventory modification: DISABLED"
echo "Payment verification: REQUIRED"
echo ""
echo "No database migrations applied."
echo "No additional server started."

