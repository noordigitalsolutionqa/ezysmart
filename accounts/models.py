from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator


phone_validator = RegexValidator(
    regex=r'^[6-9][0-9]{9}$',
    message='Enter a valid 10-digit Indian mobile number.'
)

pincode_validator = RegexValidator(
    regex=r'^[1-9][0-9]{5}$',
    message='Enter a valid Indian PIN code.'
)


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    phone = models.CharField(
        max_length=10,
        validators=[phone_validator],
        blank=True
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username


class Address(models.Model):

    ADDRESS_TYPES = [
        ('home', 'Home'),
        ('work', 'Work'),
        ('other', 'Other')
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='addresses'
    )

    full_name = models.CharField(max_length=150)

    phone = models.CharField(
        max_length=10,
        validators=[phone_validator]
    )

    address_line1 = models.CharField(max_length=250)
    address_line2 = models.CharField(max_length=250, blank=True)
    landmark = models.CharField(max_length=150, blank=True)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100, default='Kerala')

    pincode = models.CharField(
        max_length=6,
        validators=[pincode_validator]
    )

    country = models.CharField(max_length=100, default='India')

    address_type = models.CharField(
        max_length=10,
        choices=ADDRESS_TYPES,
        default='home'
    )

    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_default', '-created_at']
        verbose_name_plural = 'Addresses'
        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                condition=models.Q(is_default=True),
                name='one_default_address_per_user'
            )
        ]

    def __str__(self):
        return f'{self.full_name}, {self.city}, {self.pincode}'
