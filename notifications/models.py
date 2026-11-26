from django.db import models
from django.conf import settings
from django.utils import timezone

from orders.models import Order


class NotificationSettings(models.Model):

    email_enabled = models.BooleanField(default=False)

    whatsapp_enabled = models.BooleanField(default=False)

    business_phone = models.CharField(
        max_length=20,
        blank=True
    )

    support_email = models.EmailField(blank=True)

    store_url = models.URLField(blank=True)

    def __str__(self):
        return 'Notification Settings'


class NotificationPreference(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )

    marketing_email = models.BooleanField(default=False)

    marketing_whatsapp = models.BooleanField(default=False)

    abandoned_cart_email = models.BooleanField(default=False)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username


class Notification(models.Model):

    CHANNELS = [
        ('email', 'Email'),
        ('whatsapp', 'WhatsApp')
    ]

    STATUSES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled')
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    channel = models.CharField(
        max_length=20,
        choices=CHANNELS
    )

    event = models.CharField(max_length=50)

    recipient = models.CharField(max_length=254)

    subject = models.CharField(max_length=200)

    message = models.TextField()

    reference = models.CharField(
        max_length=150,
        unique=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUSES,
        default='pending'
    )

    attempts = models.PositiveIntegerField(default=0)

    last_error = models.CharField(
        max_length=250,
        blank=True
    )

    scheduled_at = models.DateTimeField(
        default=timezone.now
    )

    processing_at = models.DateTimeField(
        null=True,
        blank=True
    )

    sent_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        ordering = ['-created_at']

        indexes = [
            models.Index(
                fields=['status', 'scheduled_at']
            )
        ]

    def __str__(self):
        return f'{self.event}: {self.status}'
