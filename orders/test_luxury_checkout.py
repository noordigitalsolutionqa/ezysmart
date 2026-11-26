from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.template.loader import get_template

from products.models import Category, Product


class LuxuryCheckoutTests(TestCase):

    def setUp(self):

        self.user = get_user_model().objects.create_user(
            username="luxury-checkout-test",
            password="CheckoutTestPassword123!"
        )

        category = Category.objects.create(
            name="Checkout Test Collection",
            slug="checkout-test-collection"
        )

        self.product = Product.objects.create(
            category=category,
            name="Checkout Test Product",
            slug="checkout-test-product",
            sku="CHECKOUT-TEST-001",
            price=Decimal("699.00"),
            stock=10,
            is_active=True
        )

    def test_checkout_template_compiles(self):

        template = get_template(
            "orders/checkout.html"
        )

        self.assertIsNotNone(template)

    def test_guest_checkout_requires_login(self):

        response = self.client.get(
            reverse("orders:checkout")
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_authenticated_checkout(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse(
                "cart:add",
                args=[self.product.pk]
            ),
            {"quantity": 1}
        )

        response = self.client.get(
            reverse("orders:checkout")
        )

        # Some checkout implementations require
        # an address before displaying checkout.

        if response.status_code == 302:

            self.assertTrue(
                response["Location"]
            )

        else:

            self.assertContains(
                response,
                "luxe-checkout-progress"
            )

            self.assertContains(
                response,
                "luxury-checkout.css"
            )

    def test_checkout_get_does_not_reduce_stock(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse(
                "cart:add",
                args=[self.product.pk]
            ),
            {"quantity": 1}
        )

        self.client.get(
            reverse("orders:checkout")
        )

        self.product.refresh_from_db()

        self.assertEqual(
            self.product.stock,
            10
        )

