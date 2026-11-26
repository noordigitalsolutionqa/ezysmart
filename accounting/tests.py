from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .tax import calculate_gst
from .models import BusinessProfile
from .analytics import accounting_summary


class AccountingTests(TestCase):

    def test_intrastate_gst(self):

        result = calculate_gst(1180, 18, False)

        self.assertEqual(
            result['taxable_value'],
            Decimal('1000.00')
        )

        self.assertEqual(result['cgst'], 90)
        self.assertEqual(result['sgst'], 90)
        self.assertEqual(result['igst'], 0)

    def test_interstate_gst_calculation(self):

        result = calculate_gst(1180, 18, True)

        self.assertEqual(result['igst'], 180)
        self.assertEqual(result['cgst'], 0)
        self.assertEqual(result['sgst'], 0)

    def test_zero_gst(self):

        result = calculate_gst(500, 0, False)

        self.assertEqual(result['taxable_value'], 500)
        self.assertEqual(result['cgst'], 0)
        self.assertEqual(result['sgst'], 0)

    def test_tax_total_reconciliation(self):

        result = calculate_gst('699.99', 18, False)

        total = (
            result['taxable_value']
            + result['cgst']
            + result['sgst']
            + result['igst']
        )

        self.assertEqual(total, Decimal('699.99'))

    def test_invalid_tax_rate(self):

        with self.assertRaises(ValueError):
            calculate_gst(100, -5, False)

    def test_gst_disabled_by_default(self):

        profile = BusinessProfile.objects.create()

        self.assertFalse(profile.gst_enabled)

    def test_customer_access_denied(self):

        customer = User.objects.create_user(
            username='accountingcustomer'
        )

        self.client.force_login(customer)

        response = self.client.get(
            reverse('accounting:overview')
        )

        self.assertEqual(response.status_code, 302)

    def test_admin_access(self):

        admin = User.objects.create_superuser(
            username='accountingadmin',
            password='TestPassword839!'
        )

        self.client.force_login(admin)

        response = self.client.get(
            reverse('accounting:overview')
        )

        self.assertEqual(response.status_code, 200)

    def test_empty_accounting(self):

        data = accounting_summary()

        self.assertEqual(data['verified_sales'], 0)
        self.assertEqual(data['total_expenses'], 0)
        self.assertEqual(data['invoice_count'], 0)
