from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PerformanceTests(TestCase):

    def test_gzip_middleware_enabled(self):

        self.assertIn(

            "django.middleware.gzip.GZipMiddleware",

            settings.MIDDLEWARE

        )

    def test_homepage_available(self):

        response = self.client.get("/")

        self.assertEqual(
            response.status_code,
            200
        )

    def test_catalogue_available(self):

        response = self.client.get(
            reverse("products:list")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_cart_available(self):

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_account_private_cache(self):

        user = get_user_model().objects.create_user(
            username="performance-private-test"
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(

            "no-store",

            response.headers.get(
                "Cache-Control",
                ""
            )

        )

    def test_guest_account_redirect(self):

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.status_code,
            302
        )

