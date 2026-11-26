from django.test import TestCase
from django.urls import reverse
from products.models import Category, Product


class CartTests(TestCase):

    def setUp(self):

        category = Category.objects.create(
            name='Test Fashion',
            slug='test-fashion'
        )

        self.product = Product.objects.create(
            category=category,
            name='Test Kurti',
            slug='test-kurti',
            sku='TEST-001',
            description='Test product',
            price=499,
            mrp=799,
            stock=5
        )

    def test_cart_page(self):
        response = self.client.get(reverse('cart:detail'))
        self.assertEqual(response.status_code, 200)

    def test_add_product(self):

        self.client.post(
            reverse('cart:add', args=[self.product.pk]),
            {'quantity': 2}
        )

        cart = self.client.session['shopping_cart']
        self.assertEqual(len(cart), 1)
        self.assertEqual(list(cart.values())[0]['quantity'], 2)

    def test_stock_validation(self):

        self.client.post(
            reverse('cart:add', args=[self.product.pk]),
            {'quantity': 100}
        )

        self.assertFalse(
            self.client.session.get('shopping_cart', {})
        )

    def test_remove_product(self):

        self.client.post(
            reverse('cart:add', args=[self.product.pk]),
            {'quantity': 1}
        )

        key = f'{self.product.pk}:0'

        self.client.post(
            reverse('cart:remove', args=[key])
        )

        self.assertEqual(
            self.client.session['shopping_cart'],
            {}
        )

    def test_negative_quantity(self):

        self.client.post(
            reverse('cart:add', args=[self.product.pk]),
            {'quantity': -5}
        )

        self.assertFalse(
            self.client.session.get('shopping_cart', {})
        )

    def test_get_cannot_add_product(self):

        response = self.client.get(
            reverse('cart:add', args=[self.product.pk])
        )

        self.assertEqual(response.status_code, 405)
