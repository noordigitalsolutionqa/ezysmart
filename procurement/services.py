from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from inventory.models import StockMovement
from products.models import Product, ProductVariant

from .models import PurchaseOrder, SupplierPayment


def require_permission(actor, permission):

    if not actor.is_active or not actor.has_perm(permission):
        raise ValueError('Access denied.')


@transaction.atomic
def confirm_purchase(purchase_id, actor):

    require_permission(
        actor,
        'procurement.change_purchaseorder'
    )

    purchase = PurchaseOrder.objects.select_for_update().get(
        pk=purchase_id
    )

    if purchase.status != 'draft':
        raise ValueError('Only draft purchases can be confirmed.')

    items = list(purchase.items.all())

    if not items:
        raise ValueError('Add at least one purchase item.')

    for item in items:
        item.full_clean()

    subtotal = sum(
        (item.total for item in items),
        Decimal('0.00')
    )

    purchase.subtotal = subtotal
    purchase.total = subtotal + purchase.shipping_cost
    purchase.status = 'ordered'

    purchase.save(
        update_fields=['subtotal', 'total', 'status']
    )

    return purchase


@transaction.atomic
def receive_purchase(purchase_id, actor):

    require_permission(
        actor,
        'procurement.change_purchaseorder'
    )

    purchase = PurchaseOrder.objects.select_for_update().get(
        pk=purchase_id
    )

    if purchase.status != 'ordered':
        raise ValueError('Purchase must be ordered before receiving.')

    updated = PurchaseOrder.objects.filter(
        pk=purchase.pk,
        status='ordered'
    ).update(
        status='received',
        received_at=timezone.now()
    )

    if updated != 1:
        raise ValueError('Purchase has already been processed.')

    for item in purchase.items.all().order_by(
        'product_id', 'variant_id'
    ):

        item.full_clean()

        if item.variant_id:

            inventory = ProductVariant.objects.select_for_update().get(
                pk=item.variant_id,
                product_id=item.product_id
            )

        else:

            inventory = Product.objects.select_for_update().get(
                pk=item.product_id
            )

        old_stock = inventory.stock
        new_stock = old_stock + item.quantity

        old_value = inventory.cost_price * old_stock
        purchase_value = item.unit_cost * item.quantity

        average_cost = (
            (old_value + purchase_value) / new_stock
        ).quantize(
            Decimal('0.01'),
            rounding=ROUND_HALF_UP
        )

        type(inventory).objects.filter(
            pk=inventory.pk
        ).update(
            stock=F('stock') + item.quantity,
            cost_price=average_cost
        )

        StockMovement.objects.create(
            product_id=item.product_id,
            variant_id=item.variant_id,
            movement_type='purchase',
            quantity=item.quantity,
            reference=purchase.number,
            performed_by=actor,
            note=f'Purchase cost: {item.unit_cost}'
        )

    purchase.refresh_from_db()

    return purchase


@transaction.atomic
def cancel_purchase(purchase_id, actor):

    require_permission(
        actor,
        'procurement.change_purchaseorder'
    )

    purchase = PurchaseOrder.objects.select_for_update().get(
        pk=purchase_id
    )

    if purchase.status not in ('draft', 'ordered'):
        raise ValueError('This purchase cannot be cancelled.')

    if purchase.amount_paid > 0:
        raise ValueError(
            'Resolve supplier payments before cancellation.'
        )

    purchase.status = 'cancelled'
    purchase.save(update_fields=['status'])

    return purchase


@transaction.atomic
def record_supplier_payment(
    purchase_id,
    amount,
    method,
    reference,
    actor
):

    require_permission(
        actor,
        'procurement.add_supplierpayment'
    )

    purchase = PurchaseOrder.objects.select_for_update().get(
        pk=purchase_id
    )

    if purchase.status not in ('ordered', 'received'):
        raise ValueError('Invalid purchase status.')

    amount = Decimal(str(amount))

    if not amount.is_finite() or amount <= 0:
        raise ValueError('Invalid payment amount.')

    if amount != amount.quantize(Decimal('0.01')):
        raise ValueError('Use a maximum of two decimal places.')

    if amount > purchase.balance_due:
        raise ValueError('Payment exceeds outstanding balance.')

    reference = reference.strip().upper()

    if not reference:
        raise ValueError('Payment reference required.')

    payment = SupplierPayment(
        purchase=purchase,
        amount=amount,
        method=method,
        reference=reference,
        recorded_by=actor
    )

    payment.full_clean()
    payment.save()

    purchase.amount_paid += amount

    purchase.save(update_fields=['amount_paid'])

    return payment
