from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product


class PremiumBagTests(TestCase):

    def setUp(self):

        category = Category.objects.create(
            name="Premium Bag Test",
            slug="premium-bag-test"
        )

        self.product = Product.objects.create(
            category=category,
            name="Test Fashion Product",
            slug="test-fashion-bag-product",
            sku="BAG-TEST-001",
            price=Decimal("599.00"),
            mrp=Decimal("799.00"),
            stock=5,
            is_active=True
        )

    def add_product(self):

        return self.client.post(
            reverse(
                "cart:add",
                args=[self.product.pk]
            ),
            {"quantity": 1}
        )

    def test_empty_bag(self):

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            "Your bag is waiting."
        )

    def test_product_added(self):

        self.add_product()

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            self.product.name
        )

        self.assertContains(
            response,
            "Proceed to Checkout"
        )

        self.assertEqual(
            response.context["subtotal"],
            Decimal("599.00")
        )

    def test_quantity_update(self):

        self.add_product()

        key = f"{self.product.pk}:0"

        self.client.post(
            reverse(
                "cart:update",
                args=[key]
            ),
            {"quantity": 3}
        )

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.context["subtotal"],
            Decimal("1797.00")
        )

    def test_stock_limit(self):

        self.add_product()

        key = f"{self.product.pk}:0"

        self.client.post(
            reverse(
                "cart:update",
                args=[key]
            ),
            {"quantity": 100}
        )

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.context["subtotal"],
            Decimal("599.00")
        )

    def test_remove_product(self):

        self.add_product()

        key = f"{self.product.pk}:0"

        self.client.post(
            reverse(
                "cart:remove",
                args=[key]
            )
        )

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            "Your bag is waiting."
        )

    def test_savings_calculation(self):

        self.add_product()

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.context["savings"],
            Decimal("200.00")
        )

    def test_cart_session_isolation(self):

        from django.test import Client

        self.add_product()

        other_client = Client()

        response = other_client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            "Your bag is waiting."
        )

