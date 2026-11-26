from django.db import models
from django.conf import settings
from products.models import Product, ProductVariant


class StockMovement(models.Model):

    MOVEMENT_TYPES = [
        ('purchase', 'Stock Purchase'),
        ('sale', 'Customer Sale'),
        ('cancellation', 'Order Cancellation'),
        ('return', 'Customer Return'),
        ('adjustment', 'Manual Adjustment'),
        ('damage', 'Damaged Stock'),
    ]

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

    movement_type = models.CharField(
        max_length=30,
        choices=MOVEMENT_TYPES
    )

    quantity = models.IntegerField()

    reference = models.CharField(max_length=150)

    note = models.TextField(blank=True)

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.product.name}: {self.quantity}'


class StockAdjustment(models.Model):

    REASONS = [
        ('correction', 'Stock Correction'),
        ('damage', 'Damaged Merchandise'),
        ('lost', 'Lost Merchandise'),
        ('opening', 'Opening Stock'),
        ('other', 'Other')
    ]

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

    quantity = models.IntegerField(
        help_text='Positive to add stock, negative to remove stock.'
    )

    reason = models.CharField(
        max_length=30,
        choices=REASONS
    )

    note = models.TextField()

    applied = models.BooleanField(default=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.product.name}: {self.quantity}'
