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

