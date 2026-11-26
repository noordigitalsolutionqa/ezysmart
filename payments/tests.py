from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User

from orders.models import Order

from .models import PaymentTransaction, PaymentSettings
from .services import verify_payment, record_cod_payment
from .upi import generate_upi_uri, generate_qr


class PaymentTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='paymentcustomer'
        )

        self.admin = User.objects.create_superuser(
            username='paymentadmin',
            password='TestPassword839!'
        )

        self.order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            email='test@example.com',
            phone='9876543210',
            address_line1='Test Address',
            city='Kozhikode',
            district='Kozhikode',
            state='Kerala',
            pincode='673001',
            subtotal=Decimal('499.00'),
            shipping_charge=Decimal('49.00'),
            total=Decimal('548.00'),
            payment_method='upi'
        )

        self.payment = PaymentTransaction.objects.create(
            order=self.order,
            amount=self.order.total,
            reference='TEST123456789'
        )

    def test_reference_does_not_mark_paid(self):

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.payment_status,
            'unpaid'
        )

    def test_admin_verification(self):

        verify_payment(self.payment.pk, self.admin)

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.payment_status,
            'paid'
        )

    def test_customer_cannot_verify(self):

        with self.assertRaises(ValueError):

            verify_payment(
                self.payment.pk,
                self.user
            )

    def test_duplicate_verification(self):

        verify_payment(self.payment.pk, self.admin)

        with self.assertRaises(ValueError):

            verify_payment(
                self.payment.pk,
                self.admin
            )

    def test_amount_mismatch(self):

        self.payment.amount = Decimal('1.00')
        self.payment.save()

        with self.assertRaises(ValueError):

            verify_payment(
                self.payment.pk,
                self.admin
            )

    def test_qr_generation(self):

        merchant = PaymentSettings(
            merchant_name='Ezy Smart Shop',
            upi_id='demo@example'
        )

        uri = generate_upi_uri(
            merchant,
            self.order
        )

        self.assertTrue(uri.startswith('upi://pay?'))

        self.assertIn('am=548.00', uri)

        self.assertTrue(
            generate_qr(uri).startswith(b'\x89PNG')
        )

    def test_cod_reconciliation(self):

        self.order.payment_method = 'cod'
        self.order.status = 'delivered'
        self.order.save()

        record_cod_payment(
            self.order.pk,
            self.admin
        )

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.payment_status,
            'paid'
        )
