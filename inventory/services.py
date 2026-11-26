from django.db import transaction
from django.db.models import F

from products.models import Product, ProductVariant

from .models import StockAdjustment, StockMovement


@transaction.atomic
def apply_adjustment(adjustment_id, actor):

    if not actor.has_perm('inventory.change_stockadjustment'):
        raise ValueError('Access denied.')

    item = StockAdjustment.objects.select_for_update().get(
        pk=adjustment_id
    )

    if item.applied:
        raise ValueError('Adjustment already applied.')

    if item.quantity == 0:
        raise ValueError('Adjustment cannot be zero.')

    if item.reason in ('damage', 'lost') and item.quantity > 0:
        raise ValueError('Damage or loss must reduce stock.')

    if item.variant_id:

        inventory = ProductVariant.objects.select_for_update().filter(
            pk=item.variant_id,
            product_id=item.product_id
        ).first()

        if not inventory:
            raise ValueError('Invalid product variant.')

    else:

        inventory = Product.objects.select_for_update().get(
            pk=item.product_id
        )

        if inventory.variants.exists():
            raise ValueError('Select a product variant.')

    updated = StockAdjustment.objects.filter(
        pk=item.pk,
        applied=False
    ).update(applied=True)

    if updated != 1:
        raise ValueError('Adjustment already processed.')

    changed = type(inventory).objects.filter(
        pk=inventory.pk,
        stock__gte=max(0, -item.quantity)
    ).update(
        stock=F('stock') + item.quantity
    )

    if changed != 1:
        raise ValueError('Insufficient available stock.')

    StockMovement.objects.create(
        product_id=item.product_id,
        variant_id=item.variant_id,
        movement_type=(
            'damage' if item.reason == 'damage'
            else 'adjustment'
        ),
        quantity=item.quantity,
        reference=f'ADJ-{item.pk}',
        note=item.note,
        performed_by=actor
    )

    return item
