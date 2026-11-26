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

