from django.db import transaction
from django.utils import timezone

from orders.models import Order
from .models import PaymentTransaction, Refund


@transaction.atomic
def verify_payment(payment_id, actor):

    if not actor.has_perm('payments.change_paymenttransaction'):
        raise ValueError('Access denied.')

    payment = PaymentTransaction.objects.select_for_update().get(
        pk=payment_id
    )

    order = Order.objects.select_for_update().get(
        pk=payment.order_id
    )

    if payment.status != 'pending':
        raise ValueError('Payment already processed.')

    if order.payment_method != 'upi':
        raise ValueError('Invalid payment method.')

    if order.status != 'pending':
        raise ValueError('Order is not awaiting payment.')

    if order.payment_status != 'unpaid':
        raise ValueError('Order payment already processed.')

    if payment.amount != order.total:
        raise ValueError('Payment amount mismatch.')

    updated = Order.objects.filter(
        pk=order.pk,
        payment_status='unpaid',
        status='pending'
    ).update(
        payment_status='paid',
        updated_at=timezone.now()
    )

    if updated != 1:
        raise ValueError('Order changed. Refresh and retry.')

    payment.status = 'verified'
    payment.verified_by = actor
    payment.verified_at = timezone.now()

    payment.save()

    PaymentTransaction.objects.filter(
        order=order,
        status='pending'
    ).exclude(pk=payment.pk).update(
        status='rejected'
    )

    return payment


@transaction.atomic
def record_cod_payment(order_id, actor):

    if not actor.has_perm('orders.change_order'):
        raise ValueError('Access denied.')

    order = Order.objects.select_for_update().get(
        pk=order_id
    )

    if order.payment_method != 'cod':
        raise ValueError('Not a COD order.')

    if order.status != 'delivered':
        raise ValueError('Order must be delivered first.')

    if order.payment_status != 'unpaid':
        raise ValueError('Payment already processed.')

    updated = Order.objects.filter(
        pk=order.pk,
        payment_status='unpaid',
        status='delivered'
    ).update(
        payment_status='paid',
        updated_at=timezone.now()
    )

    if updated != 1:
        raise ValueError('Order changed.')

    return order


@transaction.atomic
def complete_refund(refund_id, actor, reference):

    if not actor.has_perm('payments.change_refund'):
        raise ValueError('Access denied.')

    refund = Refund.objects.select_for_update().get(
        pk=refund_id
    )

    order = Order.objects.select_for_update().get(
        pk=refund.order_id
    )

    if refund.status != 'pending':
        raise ValueError('Refund already completed.')

    if order.payment_status != 'paid':
        raise ValueError('Order has no verified payment.')

    return_request = getattr(order, 'return_request', None)

    if not return_request or return_request.status != 'received':
        raise ValueError('Returned products must be received first.')

    if refund.amount != order.total:
        raise ValueError('Only full refunds are currently supported.')

    reference = reference.strip().upper()

    if not reference:
        raise ValueError('Refund transaction reference required.')

    refund.reference = reference
    refund.status = 'completed'
    refund.completed_at = timezone.now()

    refund.save()

    order.payment_status = 'refunded'
    order.save(update_fields=['payment_status', 'updated_at'])

    return refund
