from types import SimpleNamespace

from django.test import SimpleTestCase
from django.template.loader import get_template

from orders.templatetags.premium_tracking import (
    premium_tracking
)


class PremiumTrackingTests(SimpleTestCase):

    def test_pending_order(self):

        result = premium_tracking(
            SimpleNamespace(status="pending")
        )

        self.assertEqual(
            result["timeline"][0]["state"],
            "current"
        )

        self.assertEqual(
            result["timeline"][1]["state"],
            "upcoming"
        )

    def test_shipped_order(self):

        result = premium_tracking(
            SimpleNamespace(status="shipped")
        )

        stages = result["timeline"]

        self.assertEqual(
            stages[3]["state"],
            "completed"
        )

        self.assertEqual(
            stages[4]["state"],
            "current"
        )

        self.assertEqual(
            stages[5]["state"],
            "upcoming"
        )

    def test_delivered_order(self):

        result = premium_tracking(
            SimpleNamespace(status="delivered")
        )

        self.assertEqual(
            result["timeline"][-1]["state"],
            "current"
        )

        self.assertFalse(
            any(
                stage["state"] == "upcoming"
                for stage in result["timeline"]
            )
        )

    def test_cancelled_order(self):

        result = premium_tracking(
            SimpleNamespace(status="cancelled")
        )

        self.assertTrue(
            result["terminal"]
        )

        self.assertEqual(
            result["timeline"],
            []
        )

    def test_returned_order(self):

        result = premium_tracking(
            SimpleNamespace(status="returned")
        )

        self.assertTrue(
            result["terminal"]
        )

        self.assertEqual(
            result["timeline"],
            []
        )

    def test_unknown_status(self):

        result = premium_tracking(
            SimpleNamespace(status="unknown")
        )

        self.assertTrue(
            result["unknown_status"]
        )

    def test_tracking_template_compiles(self):

        template = get_template(
            "components/premium_tracking.html"
        )

        self.assertIsNotNone(template)

    def test_order_detail_template_compiles(self):

        template = get_template(
            "orders/detail.html"
        )

        self.assertIsNotNone(template)

