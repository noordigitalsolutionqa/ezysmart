from hardening.validators import validate_store_image
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db.models import Q

from products.models import Product, Category
from orders.models import Order


class Coupon(models.Model):

    DISCOUNT_TYPES = [
        ('percentage', 'Percentage Discount'),
        ('fixed', 'Fixed Amount Discount'),
    ]

    code = models.CharField(
        max_length=40,
        unique=True
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    discount_type = models.CharField(
        max_length=20,
        choices=DISCOUNT_TYPES
    )

    discount_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    minimum_purchase = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    maximum_discount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0.01)]
    )

    categories = models.ManyToManyField(
        Category,
        blank=True
    )

    products = models.ManyToManyField(
        Product,
        blank=True
    )

    first_order_only = models.BooleanField(default=False)

    usage_limit = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    per_customer_limit = models.PositiveIntegerField(default=1)

    starts_at = models.DateTimeField()
    expires_at = models.DateTimeField()

    is_active = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.CheckConstraint(
                condition=Q(discount_value__gt=0),
                name='coupon_positive_discount'
            ),
            models.CheckConstraint(
                condition=(
                    Q(discount_type='fixed') |
                    Q(discount_value__lte=100)
                ),
                name='coupon_valid_percentage'
            )
        ]

    def clean(self):

        from django.core.exceptions import ValidationError

        if self.expires_at <= self.starts_at:
            raise ValidationError(
                'Expiry must be after the starting date.'
            )

        if self.per_customer_limit < 1:
            raise ValidationError(
                'Customer usage limit must be at least one.'
            )

    def save(self, *args, **kwargs):

        self.code = self.code.strip().upper()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.code


class CouponRedemption(models.Model):

    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.PROTECT,
        related_name='redemptions'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name='coupon_redemption'
    )

    code_snapshot = models.CharField(max_length=40)

    discount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.code_snapshot}: {self.order.order_number}'


class Banner(models.Model):

    title = models.CharField(max_length=150)

    subtitle = models.CharField(
        max_length=250,
        blank=True
    )

    image = models.ImageField(validators=[validate_store_image], 
        upload_to='banners/',
        blank=True
    )

    button_text = models.CharField(
        max_length=50,
        default='Shop Now'
    )

    target_path = models.CharField(
        max_length=250,
        default='/shop/'
    )

    background_color = models.CharField(
        max_length=7,
        default='#F1E4DD'
    )

    starts_at = models.DateTimeField()
    expires_at = models.DateTimeField()

    priority = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ['-priority', '-id']

    def clean(self):

        import re
        from django.core.exceptions import ValidationError

        if not re.fullmatch(
            r'#[0-9A-Fa-f]{6}',
            self.background_color
        ):
            raise ValidationError('Invalid background color.')

        if (
            not self.target_path.startswith('/')
            or self.target_path.startswith('//')
            or '\\' in self.target_path
        ):
            raise ValidationError(
                'Use an internal website path.'
            )

        if self.expires_at <= self.starts_at:
            raise ValidationError('Invalid campaign dates.')

    def __str__(self):
        return self.title
