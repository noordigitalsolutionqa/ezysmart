import uuid

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db.models import F, Q

from products.models import Product, ProductVariant


def purchase_number():
    return 'PO-' + uuid.uuid4().hex[:16].upper()


class Supplier(models.Model):

    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, default='Kerala')
    pincode = models.CharField(max_length=6, blank=True)

    gstin = models.CharField(max_length=15, blank=True)
    website = models.URLField(blank=True)

    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class PurchaseOrder(models.Model):

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('ordered', 'Ordered'),
        ('received', 'Received'),
        ('cancelled', 'Cancelled'),
    ]

    number = models.CharField(
        max_length=30,
        unique=True,
        default=purchase_number,
        editable=False
    )

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchase_orders'
    )

    supplier_invoice = models.CharField(
        max_length=100,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )

    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    shipping_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    total = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    amount_paid = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    expected_delivery = models.DateField(
        null=True,
        blank=True
    )

    received_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def balance_due(self):
        return self.total - self.amount_paid

    def __str__(self):
        return self.number


class PurchaseItem(models.Model):

    purchase = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    unit_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name='purchase_quantity_positive'
            ),
            models.CheckConstraint(
                condition=Q(unit_cost__gte=0),
                name='purchase_cost_nonnegative'
            )
        ]

    @property
    def total(self):
        return self.quantity * self.unit_cost

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.variant_id:
            if self.variant.product_id != self.product_id:
                raise ValidationError(
                    'Variant does not belong to this product.'
                )

        elif self.product_id and self.product.variants.exists():
            raise ValidationError(
                'Select the appropriate product variant.'
            )

    def __str__(self):
        return f'{self.product.name} x {self.quantity}'


class SupplierPayment(models.Model):

    purchase = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    method = models.CharField(
        max_length=30,
        choices=[
            ('cash', 'Cash'),
            ('upi', 'UPI'),
            ('bank', 'Bank Transfer'),
            ('other', 'Other')
        ]
    )

    reference = models.CharField(
        max_length=150,
        unique=True
    )

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.purchase.number}: {self.amount}'
