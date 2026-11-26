from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.template.loader import render_to_string
from django.utils import timezone
from django.db.models import F

from .models import Notification, NotificationSettings
from .messages import build_message


def queue_order_notification(order, event):

    config = NotificationSettings.objects.first()

    if not config or not config.email_enabled:
        return None

    if not order.email:
        return None

    try:
        validate_email(order.email)
    except ValidationError:
        return None

    subject, message = build_message(order, event)

    notification, created = Notification.objects.get_or_create(
        reference=f'EMAIL-{order.order_number}-{event}',
        defaults={
            'user': order.user,
            'order': order,
            'channel': 'email',
            'event': event,
            'recipient': order.email,
            'subject': subject,
            'message': message
        }
    )

    return notification


def send_notification(notification_id):

    config = NotificationSettings.objects.first()

    if not config or not config.email_enabled:
        return False

    claimed = Notification.objects.filter(
        pk=notification_id,
        status='pending',
        channel='email',
        attempts__lt=3,
        scheduled_at__lte=timezone.now()
    ).update(
        status='processing',
        processing_at=timezone.now(),
        attempts=F('attempts') + 1
    )

    if claimed != 1:
        return False

    notification = Notification.objects.get(
        pk=notification_id
    )

    try:

        html = render_to_string(
            'notifications/email.html',
            {'notification': notification}
        )

        email = EmailMultiAlternatives(
            subject=notification.subject,
            body=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[notification.recipient]
        )

        email.attach_alternative(html, 'text/html')

        if email.send(fail_silently=False) != 1:
            raise RuntimeError('Email backend did not accept message.')

    except Exception as error:

        notification.last_error = type(error).__name__

        if notification.attempts >= 3:

            notification.status = 'failed'

        else:

            notification.status = 'pending'

            notification.scheduled_at = (
                timezone.now()
                + timedelta(minutes=5 * notification.attempts)
            )

        notification.processing_at = None

        notification.save(
            update_fields=[
                'status',
                'last_error',
                'scheduled_at',
                'processing_at'
            ]
        )

        return False

    notification.status = 'sent'
    notification.sent_at = timezone.now()
    notification.processing_at = None
    notification.last_error = ''

    notification.save(
        update_fields=[
            'status',
            'sent_at',
            'processing_at',
            'last_error'
        ]
    )

    return True
