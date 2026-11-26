from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from products.models import Category, Product
from .models import WishlistItem


class WishlistTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='wishlistcustomer',
            password='TestPassword839!'
        )

        category = Category.objects.create(
            name='Test Category',
            slug='test-category'
        )

        self.product = Product.objects.create(
            category=category,
            name='Test Product',
            slug='test-product',
            sku='WISH-001',
            description='Test',
            price=299,
            stock=10
        )

    def test_login_required(self):

        response = self.client.get(
            reverse('wishlist:detail')
        )

        self.assertEqual(response.status_code, 302)

    def test_add_wishlist(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse('wishlist:add', args=[self.product.pk])
        )

        self.assertTrue(
            WishlistItem.objects.filter(
                user=self.user,
                product=self.product
            ).exists()
        )

    def test_duplicate_prevention(self):

        self.client.force_login(self.user)

        for _ in range(2):
            self.client.post(
                reverse('wishlist:add', args=[self.product.pk])
            )

        self.assertEqual(
            WishlistItem.objects.filter(user=self.user).count(),
            1
        )
