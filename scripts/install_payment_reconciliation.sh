#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

umask 077

echo "========================================"
echo " EZY SMART SHOP"
echo " PAYMENT RECONCILIATION"
echo "========================================"

python manage.py check
python manage.py test

BACKUP="backups/payment-reconciliation-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r payments "$BACKUP/"

echo "Backup: $BACKUP"

mkdir -p payments/management/commands
mkdir -p docs/payment-reconciliation

touch payments/management/__init__.py
touch payments/management/commands/__init__.py

# ========================================
# PAYMENT RECONCILIATION ENGINE
# ========================================

cat > payments/reconciliation.py <<'PY'
from decimal import Decimal
from collections import Counter

from django.db.models import Count
from django.utils import timezone

from orders.models import Order
from payments.models import PaymentTransaction, Refund


ZERO = Decimal("0.00")


def reconcile_payments():

    issues = []

    totals = {

        "orders_reviewed": 0,

        "recorded_verified_upi": ZERO,

        "recorded_paid_cod": ZERO,

        "completed_refunds": ZERO,

        "pending_payment_references": 0

    }

    def issue(code, severity, order, description):

        issues.append({

            "code": code,

            "severity": severity,

            "order_number": (
                order.order_number if order else None
            ),

            "description": description

        })

    orders = Order.objects.prefetch_related(
        "transactions"
    )

    refunds = {}

    for refund in Refund.objects.all():

        refunds[refund.order_id] = refund

        if refund.status == "completed":

            totals["completed_refunds"] += refund.amount

    for order in orders.iterator(chunk_size=200):

        totals["orders_reviewed"] += 1

        transactions = list(
            order.transactions.all()
        )

        verified = [

            transaction

            for transaction in transactions

            if transaction.status == "verified"

        ]

        pending = [

            transaction

            for transaction in transactions

            if transaction.status == "pending"

        ]

        verified_amount = sum(

            (
                transaction.amount

                for transaction in verified
            ),

            ZERO

        )

        totals[
            "pending_payment_references"
        ] += len(pending)

        if order.payment_method == "upi":

            totals[
                "recorded_verified_upi"
            ] += verified_amount

            if len(verified) > 1:

                issue(

                    "multiple_verified_transactions",

                    "CRITICAL",

                    order,

                    "More than one verified transaction."

                )

            if verified_amount > order.total:

                issue(

                    "overpayment",

                    "CRITICAL",

                    order,

                    "Verified amount exceeds order total."

                )

            if (

                order.payment_status == "paid"

                and verified_amount < order.total

            ):

                issue(

                    "underpayment",

                    "CRITICAL",

                    order,

                    "Paid order has insufficient verified funds."

                )

            if (

                verified_amount > ZERO

                and order.payment_status not in (
                    "paid", "refunded"
                )

            ):

                issue(

                    "payment_status_mismatch",

                    "CRITICAL",

                    order,

                    "Verified payment exists but order status differs."

                )

        elif order.payment_method == "cod":

            if order.payment_status == "paid":

                totals[
                    "recorded_paid_cod"
                ] += order.total

                if order.status not in (
                    "delivered", "returned"
                ):

                    issue(

                        "cod_status_mismatch",

                        "WARNING",

                        order,

                        "COD recorded as paid before delivery."

                    )

            if verified:

                issue(

                    "unexpected_cod_transaction",

                    "WARNING",

                    order,

                    "COD order contains verified UPI-style transactions."

                )

        if (

            order.status == "cancelled"

            and order.payment_status == "paid"

        ):

            issue(

                "cancelled_paid_order",

                "CRITICAL",

                order,

                "Cancelled order still recorded as paid."

            )

        if (

            order.status == "cancelled"

            and pending

        ):

            issue(

                "cancelled_pending_reference",

                "CRITICAL",

                order,

                "Cancelled order has pending payment references."

            )

        if (

            order.payment_method == "upi"

            and order.payment_status == "unpaid"

            and order.status in (

                "confirmed",

                "processing",

                "packed",

                "shipped",

                "out_for_delivery",

                "delivered"

            )

        ):

            issue(

                "unpaid_order_fulfilment",

                "CRITICAL",

                order,

                "Unpaid UPI order has entered fulfilment."

            )

        if len(pending) > 1:

            issue(

                "multiple_pending_references",

                "WARNING",

                order,

                "Multiple payment references require review."

            )

        for transaction in pending:

            if transaction.amount != order.total:

                issue(

                    "pending_amount_mismatch",

                    "WARNING",

                    order,

                    "Pending payment amount differs from order total."

                )

        refund = refunds.get(order.pk)

        if refund:

            if refund.amount <= ZERO:

                issue(

                    "invalid_refund_amount",

                    "CRITICAL",

                    order,

                    "Refund amount is not positive."

                )

            if refund.amount > order.total:

                issue(

                    "excess_refund",

                    "CRITICAL",

                    order,

                    "Refund exceeds original order total."

                )

            if (

                refund.status == "completed"

                and order.payment_status != "refunded"

            ):

                issue(

                    "refund_status_mismatch",

                    "CRITICAL",

                    order,

                    "Completed refund does not match payment status."

                )

            if (

                refund.status == "completed"

                and refund.amount != order.total

            ):

                issue(

                    "partial_refund_review",

                    "WARNING",

                    order,

                    "Completed refund differs from full order total."

                )

        if (

            order.payment_status == "refunded"

            and (

                not refund

                or refund.status != "completed"

            )

        ):

            issue(

                "missing_completed_refund",

                "CRITICAL",

                order,

                "Refunded order has no completed refund record."

            )

        expected_total = (

            order.subtotal

            + order.shipping_charge

            - order.discount

        )

        if expected_total != order.total:

            issue(

                "order_total_mismatch",

                "CRITICAL",

                order,

                "Subtotal, shipping and discount do not match total."

            )

    duplicates = PaymentTransaction.objects.values(

        "reference"

    ).annotate(

        occurrences=Count("id")

    ).filter(

        occurrences__gt=1

    )

    for duplicate in duplicates:

        issue(

            "duplicate_payment_reference",

            "CRITICAL",

            None,

            "Duplicate transaction reference detected."

        )

    counts = Counter(

        item["severity"]

        for item in issues

    )

    recorded_net = (

        totals["recorded_verified_upi"]

        + totals["recorded_paid_cod"]

        - totals["completed_refunds"]

    )

    totals["recorded_net_payments"] = recorded_net

    return {

        "generated_at": timezone.now().isoformat(),

        "source": "Local database records only",

        "bank_reconciled": False,

        "totals": {

            key: str(value)

            if isinstance(value,Decimal)

            else value

            for key,value in totals.items()

        },

        "critical_issues": counts["CRITICAL"],

        "warnings": counts["WARNING"],

        "issues": issues

    }

PY

# ========================================
# RECONCILIATION MANAGEMENT COMMAND
# ========================================

cat > payments/management/commands/reconcile_payments.py <<'PY'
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

PY

# ========================================
# SAFE INVENTORY RECOVERY REVIEW
# ========================================

cat > payments/management/commands/review_stock_recovery.py <<'PY'
from django.core.management.base import BaseCommand
from django.apps import apps


class Command(BaseCommand):

    help = "Review unpaid reservations before stock recovery."

    def handle(self, *args, **options):

        Order = apps.get_model(
            "orders","Order"
        )

        PaymentTransaction = apps.get_model(
            "payments","PaymentTransaction"
        )

        from datetime import timedelta
        from django.utils import timezone

        cutoff = timezone.now() - timedelta(
            minutes=30
        )

        orders = Order.objects.filter(

            payment_method="upi",

            payment_status="unpaid",

            status="pending",

            created_at__lte=cutoff

        ).prefetch_related("items")

        eligible = 0
        protected = 0
        potential_units = 0

        self.stdout.write(

            "\nEZY SMART SHOP — STOCK RECOVERY REVIEW"

        )

        self.stdout.write("=" * 50)

        for order in orders:

            references = PaymentTransaction.objects.filter(

                order=order

            ).exists()

            units = sum(

                item.quantity

                for item in order.items.all()

            )

            if references:

                protected += 1

                status = "PAYMENT REFERENCE EXISTS"

            else:

                eligible += 1

                potential_units += units

                status = "BANK VERIFICATION REQUIRED"

            self.stdout.write(

                f"{order.order_number} | "

                f"{units} units | {status}"

            )

        self.stdout.write("\n" + "=" * 50)

        self.stdout.write(

            f"Review candidates: {eligible}"

        )

        self.stdout.write(

            f"Protected orders: {protected}"

        )

        self.stdout.write(

            f"Potential recoverable units: {potential_units}"

        )

        self.stdout.write(

            "No stock restored automatically."

        )

        self.stdout.write(

            "Use the existing authorized cancellation "

            "workflow only after confirming non-payment."

        )

PY

# ========================================
# REGRESSION TESTS
# ========================================

cat > payments/test_reconciliation.py <<'PY'
from decimal import Decimal
from io import StringIO
from uuid import uuid4
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.core.management import call_command
from django.core.management.base import CommandError

from orders.models import Order
from payments.models import PaymentTransaction

from payments.reconciliation import reconcile_payments


class PaymentReconciliationTests(TestCase):

    def setUp(self):

        self.user = get_user_model().objects.create_user(

            username="reconciliation-test",

            password="Reconciliation-Test-123"

        )

    def create_order(self, **kwargs):

        values = {

            "user": self.user,

            "checkout_token": uuid4(),

            "full_name": "Test Customer",

            "email": "test@example.com",

            "phone": "9876543210",

            "subtotal": Decimal("500.00"),

            "shipping_charge": Decimal("0.00"),

            "discount": Decimal("0.00"),

            "total": Decimal("500.00"),

            "payment_method": "upi",

            "payment_status": "unpaid",

            "status": "pending"

        }

        values.update(kwargs)

        return Order.objects.create(**values)

    def transaction(self, order, amount, status="verified"):

        return PaymentTransaction.objects.create(

            order=order,

            method="upi",

            amount=Decimal(amount),

            reference=uuid4().hex.upper(),

            status=status

        )

    def issue_codes(self):

        return {

            issue["code"]

            for issue in reconcile_payments()["issues"]

        }

    def test_empty_database(self):

        report = reconcile_payments()

        self.assertEqual(

            report["critical_issues"],0

        )

    def test_valid_paid_order(self):

        order = self.create_order(

            payment_status="paid"

        )

        self.transaction(order,"500.00")

        self.assertEqual(

            reconcile_payments()["critical_issues"],0

        )

    def test_underpayment_detected(self):

        order = self.create_order(

            payment_status="paid"

        )

        self.transaction(order,"100.00")

        self.assertIn(

            "underpayment",

            self.issue_codes()

        )

    def test_overpayment_detected(self):

        order = self.create_order(

            payment_status="paid"

        )

        self.transaction(order,"700.00")

        self.assertIn(

            "overpayment",

            self.issue_codes()

        )

    def test_verified_unpaid_mismatch(self):

        order = self.create_order()

        self.transaction(order,"500.00")

        self.assertIn(

            "payment_status_mismatch",

            self.issue_codes()

        )

    def test_unpaid_fulfilment_detected(self):

        self.create_order(

            status="shipped"

        )

        self.assertIn(

            "unpaid_order_fulfilment",

            self.issue_codes()

        )

    def test_cancelled_paid_detected(self):

        self.create_order(

            status="cancelled",

            payment_status="paid"

        )

        self.assertIn(

            "cancelled_paid_order",

            self.issue_codes()

        )

    def test_total_mismatch_detected(self):

        self.create_order(

            total=Decimal("700.00")

        )

        self.assertIn(

            "order_total_mismatch",

            self.issue_codes()

        )

    def test_missing_refund_detected(self):

        self.create_order(

            payment_status="refunded"

        )

        self.assertIn(

            "missing_completed_refund",

            self.issue_codes()

        )

    def test_audit_does_not_modify_order(self):

        order = self.create_order()

        reconcile_payments()

        order.refresh_from_db()

        self.assertEqual(

            order.payment_status,"unpaid"

        )

        self.assertEqual(

            order.status,"pending"

        )

    def test_pending_reference_count(self):

        order = self.create_order()

        self.transaction(

            order,

            "500.00",

            status="pending"

        )

        report = reconcile_payments()

        self.assertEqual(

            report["totals"]["pending_payment_references"],

            1

        )

    def test_strict_reconciliation(self):

        self.create_order(

            payment_status="paid"

        )

        with TemporaryDirectory() as directory:

            destination = Path(directory) / "report.json"

            with patch(

                "payments.management.commands."

                "reconcile_payments.Path",

                return_value=destination

            ):

                with self.assertRaises(CommandError):

                    call_command(

                        "reconcile_payments",

                        "--strict",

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
        payments/reconciliation.py \
        payments/test_reconciliation.py \
        payments/management/commands/reconcile_payments.py \
        payments/management/commands/review_stock_recovery.py
    do

        if [ -f "$BACKUP/$FILE" ]; then

            cp "$BACKUP/$FILE" "$FILE"

        else

            rm -f "$FILE"

        fi

    done

    echo "Previous payment files restored."

}

if ! python manage.py check; then

    rollback
    exit 1

fi

if ! python manage.py test payments.test_reconciliation; then

    rollback
    exit 1

fi

if ! python manage.py test; then

    rollback
    exit 1

fi

echo ""
echo "Running payment reconciliation..."

python manage.py reconcile_payments

echo ""
echo "Reviewing potential inventory recovery..."

python manage.py review_stock_recovery

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PAYMENT RECONCILIATION INSTALLED"
echo "========================================"

echo ""
echo "Backup: $BACKUP"
echo "Report: docs/payment-reconciliation/report.json"
echo ""
echo "Payment modification: DISABLED"
echo "Automatic refunds: DISABLED"
echo "Automatic stock recovery: DISABLED"
echo ""
echo "No database migrations applied."
echo "No additional server started."

