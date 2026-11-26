import uuid

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.test import RequestFactory

from accounts.models import Address
from products.models import Category, Product
from shipping.models import ShippingZone
from cart.cart import Cart

from .models import Order
from .services import create_order


class OrderTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='ordercustomer',
            email='customer@example.com',
            password='TestPassword839!'
        )

        self.address = Address.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone='9876543210',
            address_line1='Test Address',
            city='Kozhikode',
            district='Kozhikode',
            state='Kerala',
            pincode='673001'
        )

        category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=category,
            name='Test Kurti',
            slug='test-kurti',
            sku='ORDER-TEST-001',
            description='Test product',
            price=499,
            stock=5
        )

        ShippingZone.objects.create(
            name='Kerala',
            state='Kerala',
            delivery_charge=49,
            free_delivery_above=999
        )

    def make_cart(self, quantity):

        request = RequestFactory().get('/')
        request.session = self.client.session

        cart = Cart(request)
        cart.add(self.product, quantity)

        return cart

    def test_order_creation(self):

        order = create_order(
            self.user,
            self.address,
            self.make_cart(1),
            uuid.uuid4()
        )

        self.assertEqual(order.total, 548)
        self.assertEqual(order.items.count(), 1)

    def test_inventory_deduction(self):

        create_order(
            self.user,
            self.address,
            self.make_cart(2),
            uuid.uuid4()
        )

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_free_shipping(self):

        order = create_order(
            self.user,
            self.address,
            self.make_cart(3),
            uuid.uuid4()
        )

        self.assertEqual(order.shipping_charge, 0)

    def test_duplicate_order_prevention(self):

        cart = self.make_cart(1)
        token = uuid.uuid4()

        create_order(self.user, self.address, cart, token)
        create_order(self.user, self.address, cart, token)

        self.assertEqual(Order.objects.count(), 1)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)

    def test_order_privacy(self):

        order = create_order(
            self.user,
            self.address,
            self.make_cart(1),
            uuid.uuid4()
        )

        other = User.objects.create_user(
            username='anothercustomer',
            password='TestPassword839!'
        )

        self.client.force_login(other)

        response = self.client.get(
            reverse(
                'orders:detail',
                args=[order.order_number]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_insufficient_stock_rollback(self):

        cart = self.make_cart(3)

        Product.objects.filter(
            pk=self.product.pk
        ).update(stock=1)

        with self.assertRaises(ValueError):
            create_order(
                self.user,
                self.address,
                cart,
                uuid.uuid4()
            )

        self.assertEqual(Order.objects.count(), 0)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)

    def test_checkout_page(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse('cart:add', args=[self.product.pk]),
            {'quantity': 1}
        )

        response = self.client.get(
            reverse('orders:checkout')
        )

        self.assertEqual(response.status_code, 200)

    def test_checkout_submission(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse('cart:add', args=[self.product.pk]),
            {'quantity': 1}
        )

        self.client.get(reverse('orders:checkout'))

        token = self.client.session['checkout_token']

        response = self.client.post(
            reverse('orders:checkout'),
            {
                'address': self.address.pk,
                'token': token
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)

        self.assertEqual(
            self.client.session.get('shopping_cart'),
            {}
        )
