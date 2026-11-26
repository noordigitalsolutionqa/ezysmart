#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

echo "========================================"
echo " EZY SMART SHOP"
echo " COMMERCIAL LAUNCH PROTECTION"
echo "========================================"

python manage.py check
python manage.py test

BACKUP="backups/launch-protection-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"

cp -r core config "$BACKUP/"

echo "Backup: $BACKUP"

mkdir -p core/management/commands
mkdir -p docs/launch-readiness

touch core/management/__init__.py
touch core/management/commands/__init__.py

# ========================================
# COMMERCIAL READINESS ENGINE
# ========================================

cat > core/launch_readiness.py <<'PY'
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django.db.models import Q, F

from products.models import Product
from shipping.models import ShippingZone
from orders.models import Order
from payments.models import PaymentTransaction


def evaluate_launch_readiness():

    checks = []

    def add(name, count, severity, description):

        checks.append({

            "name": name,

            "count": count,

            "status": severity if count else "PASS",

            "description": description

        })

    products = Product.objects.filter(

        is_active=True,

        category__is_active=True

    )

    add(

        "empty_catalogue",

        int(not products.exists()),

        "BLOCKER",

        "At least one active product is required."

    )

    add(

        "demo_products",

        products.filter(
            sku__startswith="EZY-DEMO-"
        ).count(),

        "BLOCKER",

        "Active demonstration products must be reviewed."

    )

    add(

        "missing_product_images",

        products.filter(
            Q(image="") | Q(image__isnull=True)
        ).count(),

        "BLOCKER",

        "Active products require genuine photographs."

    )

    missing_files = 0
    invalid_variants = 0
    unavailable_products = 0

    for product in products.prefetch_related(
        "variants"
    ):

        if product.image:

            try:

                exists = product.image.storage.exists(
                    product.image.name
                )

            except Exception:

                exists = False

            if not exists:

                missing_files += 1

        variants = list(
            product.variants.all()
        )

        if variants:

            available = any(

                variant.is_active
                and variant.stock > 0

                for variant in variants

            )

            invalid_variants += sum(

                variant.is_active
                and (
                    variant.price <= 0
                    or variant.stock < 0
                )

                for variant in variants

            )

        else:

            available = product.stock > 0

        if not available:

            unavailable_products += 1

    add(

        "missing_image_files",

        missing_files,

        "BLOCKER",

        "Product image references must exist."

    )

    add(

        "invalid_product_prices",

        products.filter(
            price__lte=0
        ).count(),

        "BLOCKER",

        "Active product prices must be positive."

    )

    add(

        "invalid_mrp",

        products.filter(

            mrp__isnull=False,

            mrp__lt=F("price")

        ).count(),

        "BLOCKER",

        "MRP cannot be lower than selling price."

    )

    add(

        "invalid_product_stock",

        products.filter(
            stock__lt=0
        ).count(),

        "BLOCKER",

        "Negative product stock requires investigation."

    )

    add(

        "invalid_variants",

        invalid_variants,

        "BLOCKER",

        "Active variants require valid price and stock."

    )

    add(

        "unavailable_products",

        unavailable_products,

        "WARNING",

        "Some active products are out of stock."

    )

    add(

        "shipping_zones",

        int(

            not ShippingZone.objects.filter(
                is_active=True
            ).exists()

        ),

        "BLOCKER",

        "At least one active shipping zone is required."

    )

    add(

        "pending_payment_references",

        PaymentTransaction.objects.filter(
            status="pending"
        ).count(),

        "WARNING",

        "Pending payment references require verification."

    )

    stale_orders = Order.objects.filter(

        payment_method="upi",

        payment_status="unpaid",

        status="pending",

        created_at__lt=(
            timezone.now() - timedelta(hours=24)
        )

    )

    add(

        "ageing_unpaid_orders",

        stale_orders.count(),

        "WARNING",

        "Unpaid UPI orders older than 24 hours require review."

    )

    add(

        "development_mode",

        int(settings.DEBUG),

        "BLOCKER",

        "DEBUG must be disabled in production."

    )

    add(

        "production_database",

        int(

            "postgresql" not in

            settings.DATABASES["default"]["ENGINE"]

        ),

        "BLOCKER",

        "Production deployment requires PostgreSQL."

    )

    add(

        "secure_session_cookie",

        int(not settings.SESSION_COOKIE_SECURE),

        "BLOCKER",

        "Secure session cookies are required."

    )

    add(

        "secure_csrf_cookie",

        int(not settings.CSRF_COOKIE_SECURE),

        "BLOCKER",

        "Secure CSRF cookies are required."

    )

    add(

        "https_redirect",

        int(not settings.SECURE_SSL_REDIRECT),

        "BLOCKER",

        "HTTPS redirection must be configured."

    )

    blockers = [

        check for check in checks

        if check["status"] == "BLOCKER"

    ]

    warnings = [

        check for check in checks

        if check["status"] == "WARNING"

    ]

    return {

        "generated_at": timezone.now().isoformat(),

        "active_products": products.count(),

        "checks": checks,

        "blockers": len(blockers),

        "warnings": len(warnings),

        "automated_checks_passed": not blockers

    }

PY

# ========================================
# LAUNCH READINESS MANAGEMENT COMMAND
# ========================================

cat > core/management/commands/launch_readiness.py <<'PY'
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

PY

# ========================================
# PRODUCTION STARTUP GATE
# ========================================

cat > scripts/start_production.sh <<'SH'
#!/usr/bin/env bash

set -e

cd "$(dirname "$0")/.."

source venv/bin/activate

echo "Checking production configuration..."

python manage.py check --deploy --fail-level WARNING

python manage.py migrate --check

python manage.py launch_readiness --strict

if [ "${EZY_LAUNCH_APPROVED:-}" != "yes" ]; then

    echo "Manual launch approval is required."
    exit 1

fi

if ! command -v gunicorn >/dev/null 2>&1; then

    echo "Gunicorn is not installed."
    exit 1

fi

echo "Production startup checks passed."

exec gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 2 \
    --timeout 60

SH

chmod +x scripts/start_production.sh

# ========================================
# READ-ONLY PAYMENT AND ORDER AUDIT
# ========================================

cat > core/management/commands/audit_pending_orders.py <<'PY'
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from orders.models import Order
from payments.models import PaymentTransaction


class Command(BaseCommand):

    help = "Review ageing unpaid orders without changing them."

    def add_arguments(self, parser):

        parser.add_argument(

            "--hours",

            type=int,

            default=24

        )

    def handle(self, *args, **options):

        hours = max(
            1,
            options["hours"]
        )

        cutoff = (

            timezone.now()

            - timedelta(hours=hours)

        )

        orders = Order.objects.filter(

            payment_method="upi",

            payment_status="unpaid",

            status="pending",

            created_at__lt=cutoff

        ).order_by("created_at")

        self.stdout.write(

            f"\nUnpaid UPI orders older than {hours} hours"

        )

        self.stdout.write("-" * 50)

        for order in orders:

            pending_reference = (

                PaymentTransaction.objects.filter(

                    order=order,

                    status="pending"

                ).exists()

            )

            age = (

                timezone.now() - order.created_at

            ).total_seconds() / 3600

            self.stdout.write(

                f"{order.order_number} | "

                f"Rs.{order.total} | "

                f"{age:.1f} hours | "

                f"Pending reference: {pending_reference}"

            )

        self.stdout.write(

            f"\nTotal ageing orders: {orders.count()}"

        )

        self.stdout.write(

            "Read-only audit completed."

        )

        self.stdout.write(

            "No orders cancelled and no stock modified."

        )

PY

# ========================================
# REGRESSION TESTS
# ========================================

cat > core/test_launch_readiness.py <<'PY'
from io import StringIO

from django.test import TestCase
from django.core.management import call_command
from django.core.management.base import CommandError

from products.models import Product, Category

from core.launch_readiness import (
    evaluate_launch_readiness
)


class LaunchReadinessTests(TestCase):

    def create_product(self, **kwargs):

        category, _ = Category.objects.get_or_create(

            slug="launch-test-category",

            defaults={

                "name": "Launch Test Category",

                "is_active": True

            }

        )

        values = {

            "name": "Launch Test Product",

            "slug": "launch-test-product",

            "sku": "LAUNCH-TEST-001",

            "category": category,

            "price": 499,

            "stock": 5,

            "is_active": True

        }

        values.update(kwargs)

        return Product.objects.create(
            **values
        )

    def get_check(self, name):

        report = evaluate_launch_readiness()

        return next(

            check

            for check in report["checks"]

            if check["name"] == name

        )

    def test_empty_catalogue_blocked(self):

        check = self.get_check(
            "empty_catalogue"
        )

        self.assertEqual(

            check["status"],

            "BLOCKER"

        )

    def test_demo_product_detected(self):

        self.create_product(

            sku="EZY-DEMO-LAUNCH-TEST"

        )

        check = self.get_check(
            "demo_products"
        )

        self.assertEqual(

            check["count"],

            1

        )

    def test_missing_image_detected(self):

        self.create_product()

        check = self.get_check(
            "missing_product_images"
        )

        self.assertEqual(

            check["count"],

            1

        )

    def test_inactive_product_ignored(self):

        self.create_product(

            sku="EZY-DEMO-INACTIVE",

            is_active=False

        )

        check = self.get_check(
            "demo_products"
        )

        self.assertEqual(

            check["count"],

            0

        )

    def test_zero_price_detected(self):

        self.create_product(
            price=0
        )

        check = self.get_check(
            "invalid_product_prices"
        )

        self.assertEqual(

            check["count"],

            1

        )

    def test_invalid_mrp_detected(self):

        self.create_product(

            price=499,

            mrp=399

        )

        check = self.get_check(
            "invalid_mrp"
        )

        self.assertEqual(

            check["count"],

            1

        )

    def test_strict_command_blocks_launch(self):

        with self.assertRaises(CommandError):

            call_command(

                "launch_readiness",

                "--strict",

                stdout=StringIO()

            )

    def test_pending_order_audit(self):

        output = StringIO()

        call_command(

            "audit_pending_orders",

            stdout=output

        )

        self.assertIn(

            "Read-only audit completed",

            output.getvalue()

        )

PY

rollback() {

    echo ""
    echo "Verification failed."

    for FILE in \
        core/launch_readiness.py \
        core/test_launch_readiness.py \
        core/management/commands/launch_readiness.py \
        core/management/commands/audit_pending_orders.py
    do

        if [ -f "$BACKUP/$FILE" ]; then

            cp "$BACKUP/$FILE" "$FILE"

        else

            rm -f "$FILE"

        fi

    done

    echo "Previous core files restored."
    echo "Backup: $BACKUP"

}

if ! python manage.py check; then

    rollback
    exit 1

fi

if ! python manage.py test core.test_launch_readiness; then

    rollback
    exit 1

fi

if ! python manage.py test; then

    rollback
    exit 1

fi

echo ""
echo "Running commercial readiness audit..."

python manage.py launch_readiness

echo ""
echo "Reviewing unpaid orders..."

python manage.py audit_pending_orders --hours 24

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " LAUNCH PROTECTION INSTALLED"
echo "========================================"

echo ""
echo "Report: docs/launch-readiness/report.json"
echo "Backup: $BACKUP"
echo ""
echo "Development storefront remains available."
echo "No customer orders modified."
echo "No product records deleted."
echo "No additional server started."

