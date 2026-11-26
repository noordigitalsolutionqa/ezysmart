from django.db import transaction
from django.db.models import F

from inventory.models import StockMovement
from products.models import Product, ProductVariant

from .models import Order, OrderEvent, ReturnRequest


TRANSITIONS = {
    'pending': ['confirmed', 'cancelled'],
    'confirmed': ['processing', 'cancelled'],
    'processing': ['packed', 'cancelled'],
    'packed': ['shipped', 'cancelled'],
    'shipped': ['out_for_delivery'],
    'out_for_delivery': ['delivered'],
    'delivered': [],
    'cancelled': [],
    'returned': [],
}


def restore_stock(order, actor, movement_type):

    for item in order.items.all():

        if item.variant_id:
            ProductVariant.objects.filter(
                pk=item.variant_id
            ).update(
                stock=F('stock') + item.quantity
            )

        else:
            Product.objects.filter(
                pk=item.product_id
            ).update(
                stock=F('stock') + item.quantity
            )

        StockMovement.objects.create(
            product_id=item.product_id,
            variant_id=item.variant_id,
            movement_type=movement_type,
            quantity=item.quantity,
            reference=order.order_number,
            performed_by=actor
        )


@transaction.atomic
def change_status(order_id, new_status, actor, note=''):

    order = Order.objects.select_for_update().get(
        pk=order_id
    )

    old_status = order.status

    if old_status == new_status:
        return order

    if not actor.is_staff:

        if order.user_id != actor.pk:
            raise ValueError('Access denied.')

        if new_status != 'cancelled':
            raise ValueError('Access denied.')

        if old_status not in ('pending', 'confirmed'):
            raise ValueError(
                'This order can no longer be cancelled online.'
            )

    if new_status not in TRANSITIONS.get(old_status, []):
        raise ValueError(
            f'Cannot change {old_status} to {new_status}.'
        )


    if (
        order.payment_method == 'upi'
        and order.payment_status != 'paid'
        and new_status not in ('cancelled',)
    ):
        raise ValueError('Verify UPI payment before processing.')

    if (
        new_status == 'cancelled'
        and order.transactions.filter(status='pending').exists()
    ):
        raise ValueError('Resolve pending payment verification first.')

    if new_status == 'cancelled' and order.payment_status == 'paid':
        raise ValueError(
            'Paid orders require a separate refund workflow.'
        )

    updated = Order.objects.filter(
        pk=order.pk,
        status=old_status
    ).update(status=new_status)

    if updated != 1:
        raise ValueError('Order changed. Please refresh.')

    if new_status == 'cancelled':
        restore_stock(order, actor, 'cancellation')

    OrderEvent.objects.create(
        order=order,
        previous_status=old_status,
        new_status=new_status,
        note=note,
        performed_by=actor
    )

    order.refresh_from_db()

    return order


@transaction.atomic
def request_return(order_id, user, reason):

    order = Order.objects.select_for_update().get(
        pk=order_id,
        user=user
    )

    if order.status != 'delivered':
        raise ValueError(
            'Only delivered orders can be returned.'
        )

    reason = reason.strip()

    if not reason:
        raise ValueError('Enter a return reason.')

    item, created = ReturnRequest.objects.get_or_create(
        order=order,
        defaults={'reason': reason[:2000]}
    )

    if not created:
        raise ValueError(
            'A return request already exists.'
        )

    return item


@transaction.atomic
def process_return(return_id, new_status, actor, restock=False):

    if not actor.is_staff:
        raise ValueError('Access denied.')

    item = ReturnRequest.objects.select_for_update().get(
        pk=return_id
    )

    allowed = {
        'requested': ['approved', 'rejected'],
        'approved': ['received'],
        'received': ['completed'],
        'completed': [],
        'rejected': [],
    }

    old_status = item.status

    if new_status not in allowed.get(old_status, []):
        raise ValueError('Invalid return status change.')

    order = Order.objects.select_for_update().get(
        pk=item.order_id
    )

    if order.status != 'delivered':
        raise ValueError('Invalid order status.')

    if new_status == 'completed' and order.payment_status == 'paid':
        raise ValueError(
            'Complete the refund workflow before closing this return.'
        )

    updated = ReturnRequest.objects.filter(
        pk=item.pk,
        status=old_status
    ).update(status=new_status)

    if updated != 1:
        raise ValueError('Return changed. Please refresh.')

    if new_status == 'completed':

        if restock:
            restore_stock(order, actor, 'return')

        item.restock = restock

        order.status = 'returned'
        order.save(update_fields=['status', 'updated_at'])

        OrderEvent.objects.create(
            order=order,
            previous_status='delivered',
            new_status='returned',
            performed_by=actor
        )

    item.status = new_status

    item.save(
        update_fields=['status', 'restock', 'updated_at']
    )

    return item
