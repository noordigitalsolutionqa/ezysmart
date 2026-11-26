from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from orders.models import Order
from products.models import Category, Product

from .services import get_dashboard_data


class DashboardTests(TestCase):

    def setUp(self):

        self.admin = User.objects.create_superuser(
            username='dashboardadmin',
            password='TestPassword839!'
        )

        self.customer = User.objects.create_user(
            username='dashboardcustomer',
            password='TestPassword839!'
        )

    def test_anonymous_access(self):

        response = self.client.get(
            reverse('dashboard:index')
        )

        self.assertEqual(response.status_code, 302)

    def test_customer_access_denied(self):

        self.client.force_login(self.customer)

        response = self.client.get(
            reverse('dashboard:index')
        )

        self.assertEqual(response.status_code, 302)

    def test_staff_without_permissions(self):

        staff = User.objects.create_user(
            username='limitedstaff',
            is_staff=True
        )

        self.client.force_login(staff)

        response = self.client.get(
            reverse('dashboard:index')
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_access(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('dashboard:index')
        )

        self.assertEqual(response.status_code, 200)

    def test_empty_revenue(self):

        data = get_dashboard_data()

        self.assertEqual(
            data['total_revenue'],
            Decimal('0.00')
        )

    def test_customer_count(self):

        data = get_dashboard_data()

        self.assertEqual(
            data['total_customers'],
            1
        )

    def test_low_stock_alert(self):

        category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        Product.objects.create(
            category=category,
            name='Test Kurti',
            slug='test-kurti',
            sku='DASH-001',
            description='Test',
            price=499,
            stock=3
        )

        data = get_dashboard_data()

        self.assertEqual(
            data['low_stock_count'],
            1
        )

    def test_verified_sales_only(self):

        for payment_status, status in [
            ('paid', 'delivered'),
            ('unpaid', 'pending'),
            ('refunded', 'returned')
        ]:

            Order.objects.create(
                user=self.customer,
                full_name='Test Customer',
                phone='9876543210',
                address_line1='Test Address',
                city='Kozhikode',
                district='Kozhikode',
                state='Kerala',
                pincode='673001',
                subtotal=Decimal('499.00'),
                total=Decimal('499.00'),
                payment_status=payment_status,
                status=status
            )

        data = get_dashboard_data()

        self.assertEqual(
            data['total_revenue'],
            Decimal('499.00')
        )

    def test_chart_length(self):

        data = get_dashboard_data()

        self.assertEqual(
            len(data['sales_chart']),
            30
        )
