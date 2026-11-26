from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User

from products.models import Category, Product
from inventory.models import StockMovement, StockAdjustment
from inventory.services import apply_adjustment

from .models import Supplier, PurchaseOrder, PurchaseItem

from .services import (
    confirm_purchase,
    receive_purchase,
    record_supplier_payment
)


class ProcurementTests(TestCase):

    def setUp(self):

        self.admin = User.objects.create_superuser(
            username='inventoryadmin',
            password='TestPassword839!'
        )

        category = Category.objects.create(
            name='Fashion',
            slug='fashion'
        )

        self.product = Product.objects.create(
            category=category,
            name='Test Kurti',
            slug='test-kurti',
            sku='PROC-001',
            description='Test',
            price=699,
            cost_price=300,
            stock=10
        )

        supplier = Supplier.objects.create(
            name='Test Supplier'
        )

        self.purchase = PurchaseOrder.objects.create(
            supplier=supplier
        )

        PurchaseItem.objects.create(
            purchase=self.purchase,
            product=self.product,
            quantity=20,
            unit_cost=450
        )

    def test_purchase_total(self):

        purchase = confirm_purchase(
            self.purchase.pk,
            self.admin
        )

        self.assertEqual(purchase.total, 9000)

    def test_receive_stock(self):

        confirm_purchase(self.purchase.pk, self.admin)
        receive_purchase(self.purchase.pk, self.admin)

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 30)

    def test_average_cost(self):

        confirm_purchase(self.purchase.pk, self.admin)
        receive_purchase(self.purchase.pk, self.admin)

        self.product.refresh_from_db()

        self.assertEqual(
            self.product.cost_price,
            Decimal('400.00')
        )

    def test_duplicate_receiving(self):

        confirm_purchase(self.purchase.pk, self.admin)
        receive_purchase(self.purchase.pk, self.admin)

        with self.assertRaises(ValueError):
            receive_purchase(self.purchase.pk, self.admin)

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 30)

    def test_stock_ledger(self):

        confirm_purchase(self.purchase.pk, self.admin)
        receive_purchase(self.purchase.pk, self.admin)

        self.assertTrue(
            StockMovement.objects.filter(
                movement_type='purchase',
                quantity=20
            ).exists()
        )

    def test_supplier_payment(self):

        confirm_purchase(self.purchase.pk, self.admin)

        record_supplier_payment(
            self.purchase.pk,
            1000,
            'upi',
            'TEST-PAYMENT-001',
            self.admin
        )

        self.purchase.refresh_from_db()

        self.assertEqual(self.purchase.balance_due, 8000)

    def test_supplier_overpayment(self):

        confirm_purchase(self.purchase.pk, self.admin)

        with self.assertRaises(ValueError):

            record_supplier_payment(
                self.purchase.pk,
                10000,
                'upi',
                'TEST-PAYMENT-002',
                self.admin
            )

    def test_damaged_stock(self):

        item = StockAdjustment.objects.create(
            product=self.product,
            quantity=-2,
            reason='damage',
            note='Test damaged stock'
        )

        apply_adjustment(item.pk, self.admin)

        self.product.refresh_from_db()

        self.assertEqual(self.product.stock, 8)

    def test_negative_stock_prevention(self):

        item = StockAdjustment.objects.create(
            product=self.product,
            quantity=-100,
            reason='damage',
            note='Test excessive deduction'
        )

        with self.assertRaises(ValueError):
            apply_adjustment(item.pk, self.admin)

        self.product.refresh_from_db()
        item.refresh_from_db()

        self.assertEqual(self.product.stock, 10)
        self.assertFalse(item.applied)
