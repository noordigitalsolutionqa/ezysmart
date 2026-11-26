from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product
from wishlist.models import WishlistItem


class PremiumWishlistTests(TestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="wishlist-test-user",
            password="TestPassword123!"
        )

        self.other_user = User.objects.create_user(
            username="wishlist-other-user",
            password="TestPassword123!"
        )

        self.category = Category.objects.create(
            name="Wishlist Test Category",
            slug="wishlist-test-category"
        )

        self.product = Product.objects.create(
            name="Wishlist Test Product",
            slug="wishlist-test-product",
            sku="WISHLIST-TEST-001",
            category=self.category,
            price=Decimal("599.00"),
            stock=5,
            is_active=True
        )

    def test_guest_requires_login(self):

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_empty_wishlist(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertContains(
            response,
            "luxe-wishlist-empty"
        )

    def test_saved_product(self):

        WishlistItem.objects.create(
            user=self.user,
            product=self.product
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertContains(
            response,
            self.product.name
        )

        self.assertContains(
            response,
            "Add to Bag"
        )

    def test_other_users_wishlist_is_private(self):

        WishlistItem.objects.create(
            user=self.other_user,
            product=self.product
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertNotContains(
            response,
            self.product.name
        )

    def test_out_of_stock_product(self):

        self.product.stock = 0

        self.product.save(
            update_fields=["stock"]
        )

        WishlistItem.objects.create(
            user=self.user,
            product=self.product
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertContains(
            response,
            "Currently unavailable"
        )

        self.assertNotContains(
            response,
            "Add to Bag"
        )
