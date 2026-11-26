from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.core import mail
from django.urls import reverse

from .models import (
    Notification,
    NotificationSettings,
    NotificationPreference
)

from .services import send_notification
from .whatsapp import normalize_phone


@override_settings(
    MAILERS={
        'default': {
            'BACKEND': 'django.core.mail.backends.locmem.EmailBackend'
        }
    }
)
class NotificationTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='notificationcustomer',
            email='customer@example.com'
        )

        self.config = NotificationSettings.objects.create(
            email_enabled=True
        )

        self.notification = Notification.objects.create(
            user=self.user,
            channel='email',
            event='test',
            recipient='customer@example.com',
            subject='EZY Test Notification',
            message='Testing notification delivery.',
            reference='TEST-NOTIFICATION'
        )

    def test_indian_phone_normalization(self):

        self.assertEqual(
            normalize_phone('9876543210'),
            '919876543210'
        )

    def test_international_phone(self):

        self.assertEqual(
            normalize_phone('+91 98765 43210'),
            '919876543210'
        )

    def test_invalid_phone(self):

        with self.assertRaises(ValueError):
            normalize_phone('123')

    def test_email_delivery(self):

        self.assertTrue(
            send_notification(self.notification.pk)
        )

        self.notification.refresh_from_db()

        self.assertEqual(
            self.notification.status,
            'sent'
        )

        self.assertEqual(len(mail.outbox), 1)

    def test_duplicate_delivery_prevention(self):

        send_notification(self.notification.pk)

        send_notification(self.notification.pk)

        self.assertEqual(len(mail.outbox), 1)

    def test_disabled_email(self):

        self.config.email_enabled = False
        self.config.save()

        self.assertFalse(
            send_notification(self.notification.pk)
        )

    def test_marketing_disabled_by_default(self):

        preference = NotificationPreference.objects.create(
            user=self.user
        )

        self.assertFalse(preference.marketing_email)
        self.assertFalse(preference.marketing_whatsapp)
        self.assertFalse(preference.abandoned_cart_email)

    def test_preferences_require_login(self):

        response = self.client.get(
            reverse('notifications:preferences')
        )

        self.assertEqual(response.status_code, 302)

    def test_preferences_page(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse('notifications:preferences')
        )

        self.assertEqual(response.status_code, 200)

    def test_preferences_update(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse('notifications:preferences'),
            {'marketing_email': 'on'}
        )

        preference = NotificationPreference.objects.get(
            user=self.user
        )

        self.assertTrue(preference.marketing_email)
        self.assertFalse(preference.marketing_whatsapp)

    def test_whatsapp_requires_staff(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'notifications:whatsapp',
                args=['TEST-ORDER']
            )
        )

        self.assertEqual(response.status_code, 302)
