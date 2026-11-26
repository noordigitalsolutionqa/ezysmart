from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone

from products.models import Product, Category

from .models import Coupon
from .services import calculate_discount


class MarketingTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='marketingcustomer'
        )

        self.category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=self.category,
            name='Test Kurti',
            slug='test-kurti',
            sku='MKT-001',
            description='Test',
            price=1000,
            stock=10
        )

        now = timezone.now()

        self.coupon = Coupon.objects.create(
            code='TEST10',
            name='Test Offer',
            discount_type='percentage',
            discount_value=10,
            minimum_purchase=500,
            starts_at=now - timedelta(days=1),
            expires_at=now + timedelta(days=1),
            is_active=True
        )

        self.items = [
            {
                'product': self.product,
                'total': Decimal('1000.00')
            }
        ]

    def discount(self):

        return calculate_discount(
            'TEST10',
            self.user,
            self.items
        )[1]

    def test_percentage_discount(self):

        self.assertEqual(
            self.discount(),
            Decimal('100.00')
        )

    def test_fixed_discount(self):

        self.coupon.discount_type = 'fixed'
        self.coupon.discount_value = 150
        self.coupon.save()

        self.assertEqual(
            self.discount(),
            Decimal('150.00')
        )

    def test_maximum_discount(self):

        self.coupon.maximum_discount = 50
        self.coupon.save()

        self.assertEqual(
            self.discount(),
            Decimal('50.00')
        )

    def test_minimum_purchase(self):

        self.coupon.minimum_purchase = 2000
        self.coupon.save()

        with self.assertRaises(ValueError):
            self.discount()

    def test_expired_coupon(self):

        self.coupon.expires_at = (
            timezone.now() - timedelta(minutes=1)
        )

        self.coupon.save()

        with self.assertRaises(ValueError):
            self.discount()

    def test_inactive_coupon(self):

        self.coupon.is_active = False
        self.coupon.save()

        with self.assertRaises(ValueError):
            self.discount()

    def test_category_restriction(self):

        other = Category.objects.create(
            name='Beauty',
            slug='beauty'
        )

        self.coupon.categories.add(other)

        with self.assertRaises(ValueError):
            self.discount()

    def test_discount_cannot_exceed_total(self):

        self.coupon.discount_type = 'fixed'
        self.coupon.discount_value = 5000
        self.coupon.save()

        self.assertEqual(
            self.discount(),
            Decimal('1000.00')
        )

    def test_usage_limit(self):

        self.coupon.usage_limit = 0
        self.coupon.save()

        with self.assertRaises(ValueError):
            self.discount()

    def test_case_insensitive_code(self):

        coupon, discount = calculate_discount(
            'test10',
            self.user,
            self.items
        )

        self.assertEqual(coupon.code, 'TEST10')
        self.assertEqual(discount, Decimal('100.00'))
