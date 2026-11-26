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

