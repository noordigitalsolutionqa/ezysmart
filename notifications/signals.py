import logging

from django.db import transaction
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from orders.models import Order, OrderEvent

from .services import queue_order_notification


logger = logging.getLogger(__name__)


def safe_queue(order_id, event):

    try:

        order = Order.objects.get(pk=order_id)

        queue_order_notification(order, event)

    except Exception:

        logger.exception(
            'Notification queue failed for order %s',
            order_id
        )


@receiver(pre_save, sender=Order)
def capture_previous_order(sender, instance, **kwargs):

    instance._previous_payment_status = None

    if instance.pk:

        previous = Order.objects.filter(
            pk=instance.pk
        ).values('payment_status').first()

        if previous:

            instance._previous_payment_status = (
                previous['payment_status']
            )


@receiver(post_save, sender=Order)
def order_saved(sender, instance, created, **kwargs):

    if kwargs.get('raw'):
        return

    order_id = instance.pk

    if created:

        transaction.on_commit(
            lambda: safe_queue(order_id, 'order_created')
        )

    elif (
        instance.payment_status == 'paid'
        and getattr(
            instance,
            '_previous_payment_status',
            None
        ) != 'paid'
    ):

        transaction.on_commit(
            lambda: safe_queue(order_id, 'payment_confirmed')
        )

    elif (
        instance.payment_status == 'refunded'
        and getattr(
            instance,
            '_previous_payment_status',
            None
        ) != 'refunded'
    ):

        transaction.on_commit(
            lambda: safe_queue(order_id, 'refund_confirmed')
        )


@receiver(post_save, sender=OrderEvent)
def order_event_created(sender, instance, created, **kwargs):

    if not created or kwargs.get('raw'):
        return

    event = instance.new_status

    supported = (
        'confirmed',
        'processing',
        'packed',
        'shipped',
        'out_for_delivery',
        'delivered',
        'cancelled',
        'returned'
    )

    if event not in supported:
        return

    order_id = instance.order_id

    transaction.on_commit(
        lambda: safe_queue(order_id, event)
    )
