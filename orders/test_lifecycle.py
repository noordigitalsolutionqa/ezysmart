import uuid

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import Address
from products.models import Category, Product
from shipping.models import ShippingZone
from inventory.models import StockMovement

from .services import create_order
from .lifecycle import (
    change_status,
    request_return,
    process_return
)


class LifecycleTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='customer'
        )

        self.admin = User.objects.create_user(
            username='manager',
            is_staff=True
        )

        category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=category,
            name='Test Kurti',
            slug='test-kurti',
            sku='LIFE-001',
            price=499,
            stock=10,
            description='Test'
        )

        address = Address.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone='9876543210',
            address_line1='Test Address',
            city='Kozhikode',
            district='Kozhikode',
            state='Kerala',
            pincode='673001'
        )

        ShippingZone.objects.create(
            name='Kerala',
            state='Kerala',
            delivery_charge=49
        )

        class SampleCart:
            pass

        cart = SampleCart()

        cart.cart = {
            'test': {
                'product_id': self.product.pk,
                'variant_id': None,
                'quantity': 2
            }
        }

        self.order = create_order(
            self.user,
            address,
            cart,
            uuid.uuid4()
        )

    def test_cancel_restores_stock(self):

        change_status(
            self.order.pk,
            'cancelled',
            self.user
        )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 10)

    def test_duplicate_cancellation(self):

        for _ in range(2):

            change_status(
                self.order.pk,
                'cancelled',
                self.user
            )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 10)

        self.assertEqual(
            StockMovement.objects.filter(
                movement_type='cancellation'
            ).count(),
            1
        )

    def test_invalid_status_transition(self):

        with self.assertRaises(ValueError):

            change_status(
                self.order.pk,
                'delivered',
                self.admin
            )

    def test_customer_cannot_ship_order(self):

        with self.assertRaises(ValueError):

            change_status(
                self.order.pk,
                'shipped',
                self.user
            )

    def deliver_order(self):

        for status in [
            'confirmed',
            'processing',
            'packed',
            'shipped',
            'out_for_delivery',
            'delivered'
        ]:

            change_status(
                self.order.pk,
                status,
                self.admin
            )

    def test_return_restores_stock(self):

        self.deliver_order()

        item = request_return(
            self.order.pk,
            self.user,
            'Incorrect size'
        )

        for status in ['approved', 'received']:

            process_return(
                item.pk,
                status,
                self.admin
            )

        process_return(
            item.pk,
            'completed',
            self.admin,
            restock=True
        )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 10)

    def test_return_without_restock(self):

        self.deliver_order()

        item = request_return(
            self.order.pk,
            self.user,
            'Damaged product'
        )

        for status in ['approved', 'received', 'completed']:

            process_return(
                item.pk,
                status,
                self.admin
            )

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 8)

    def test_pending_order_cannot_be_returned(self):

        with self.assertRaises(ValueError):

            request_return(
                self.order.pk,
                self.user,
                'Test return'
            )

    def test_sale_inventory_record(self):

        self.assertTrue(
            StockMovement.objects.filter(
                movement_type='sale',
                quantity=-2,
                reference=self.order.order_number
            ).exists()
        )
