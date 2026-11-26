from django.db import models
from django.core.validators import MinValueValidator


class ShippingZone(models.Model):

    name = models.CharField(max_length=150)

    state = models.CharField(
        max_length=100,
        unique=True,
        help_text='Use * for the default interstate zone.'
    )

    delivery_charge = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    free_delivery_above = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=999,
        validators=[MinValueValidator(0)]
    )

    cod_available = models.BooleanField(default=True)

    estimated_days = models.CharField(
        max_length=100,
        default='3-7 working days'
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
