from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db.models import Q

from orders.models import Order


class BusinessProfile(models.Model):

    business_name = models.CharField(
        max_length=200,
        default='Ezy Smart Shop'
    )

    legal_name = models.CharField(
        max_length=200,
        blank=True
    )

    gstin = models.CharField(
        max_length=15,
        blank=True
    )

    address = models.TextField(blank=True)

    state = models.CharField(
        max_length=100,
        default='Kerala'
    )

    state_code = models.CharField(
        max_length=2,
        default='32'
    )

    pincode = models.CharField(
        max_length=6,
        blank=True
    )

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)

    gst_enabled = models.BooleanField(default=False)

    def __str__(self):
        return self.business_name


class InvoiceSequence(models.Model):

    financial_year = models.CharField(
        max_length=10,
        unique=True
    )

    last_number = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.financial_year


class Invoice(models.Model):

    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name='tax_invoice'
    )

    number = models.CharField(
        max_length=16,
        unique=True
    )

    financial_year = models.CharField(max_length=10)

    seller_name = models.CharField(max_length=200)
    seller_gstin = models.CharField(max_length=15)
    seller_address = models.TextField()
    seller_state = models.CharField(max_length=100)
    seller_state_code = models.CharField(max_length=2)

    customer_name = models.CharField(max_length=150)
    customer_address = models.TextField()

    place_of_supply = models.CharField(max_length=100)

    taxable_value = models.DecimalField(
        max_digits=14, decimal_places=2
    )

    cgst = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    sgst = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    igst = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    shipping_charge = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    grand_total = models.DecimalField(
        max_digits=14, decimal_places=2
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    class Meta:
        ordering = ['-issued_at']

    def __str__(self):
        return self.number


class InvoiceItem(models.Model):

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.PROTECT,
        related_name='items'
    )

    description = models.CharField(max_length=250)
    sku = models.CharField(max_length=100)
    hsn_code = models.CharField(max_length=8)

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=14, decimal_places=2
    )

    gst_rate = models.DecimalField(
        max_digits=5, decimal_places=2
    )

    taxable_value = models.DecimalField(
        max_digits=14, decimal_places=2
    )

    cgst = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    sgst = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    igst = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )

    total = models.DecimalField(
        max_digits=14, decimal_places=2
    )


class ExpenseCategory(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True
    )

    def __str__(self):
        return self.name


class Expense(models.Model):

    category = models.ForeignKey(
        ExpenseCategory,
        on_delete=models.PROTECT
    )

    description = models.CharField(max_length=250)

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    expense_date = models.DateField()

    payment_method = models.CharField(
        max_length=30,
        choices=[
            ('cash', 'Cash'),
            ('upi', 'UPI'),
            ('bank', 'Bank Transfer'),
            ('card', 'Card'),
            ('other', 'Other')
        ]
    )

    reference = models.CharField(
        max_length=150,
        blank=True
    )

    attachment = models.FileField(
        upload_to='expenses/',
        blank=True
    )

    notes = models.TextField(blank=True)

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        ordering = ['-expense_date']

        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name='expense_amount_positive'
            )
        ]

    def __str__(self):
        return self.description
