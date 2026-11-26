from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Address


class PremiumAccountTests(TestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="premium-account-test",
            email="account@example.com",
            password="AccountTestPassword123!"
        )

        self.other_user = User.objects.create_user(
            username="premium-other-account",
            email="other@example.com",
            password="OtherTestPassword123!"
        )

    def test_guest_requires_login(self):

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_authenticated_dashboard(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertContains(
            response,
            "luxe-account-hero"
        )

        self.assertContains(
            response,
            self.user.username
        )

    def test_empty_account_statistics(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.context["statistics"]["total"],
            0
        )

        self.assertEqual(
            response.context["favourite_count"],
            0
        )

    def test_private_account_information(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertNotContains(
            response,
            self.other_user.email
        )

    def test_private_cache_control(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertIn(
            "no-store",
            response.headers.get(
                "Cache-Control", ""
            )
        )

    def test_address_isolation(self):

        Address.objects.create(
            user=self.other_user,
            full_name="Private Address Owner",
            phone="9876543210",
            address_line1="Private Test Address",
            city="Kozhikode",
            district="Kozhikode",
            state="Kerala",
            pincode="673001",
            country="India",
            is_default=True
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertNotContains(
            response,
            "Private Test Address"
        )

        self.assertEqual(
            response.context["address_count"],
            0
        )

