from django.test import TestCase, override_settings
from django.urls import reverse


class MobileAuditTests(TestCase):

    def test_homepage_mobile_assets(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            "mobile-refinement.css"
        )

        self.assertContains(
            response,
            "mobile-layout.js"
        )

    def test_viewport_configuration(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            'name="viewport"'
        )

    @override_settings(DEBUG=True)
    def test_debug_audit_enabled(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            "mobile-audit.js"
        )

    @override_settings(DEBUG=False)
    def test_production_audit_disabled(self):

        response = self.client.get("/")

        self.assertNotContains(
            response,
            "mobile-audit.js"
        )

    def test_catalogue_available(self):

        response = self.client.get(
            reverse("products:list")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_search_available(self):

        response = self.client.get(
            reverse("discovery:search")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_bag_available(self):

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.status_code,
            200
        )

