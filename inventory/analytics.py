from decimal import Decimal

from django.db.models import (
    F,
    Sum,
    DecimalField,
    ExpressionWrapper
)

from products.models import Product, ProductVariant
from procurement.models import PurchaseOrder, Supplier


def calculate_value(queryset, field):

    expression = ExpressionWrapper(
        F('stock') * F(field),
        output_field=DecimalField(
            max_digits=20,
            decimal_places=2
        )
    )

    return queryset.aggregate(
        result=Sum(expression)
    )['result'] or Decimal('0.00')


def inventory_summary():

    products = Product.objects.filter(
        variants__isnull=True
    )

    variants = ProductVariant.objects.all()

    cost_value = (
        calculate_value(products, 'cost_price')
        +
        calculate_value(variants, 'cost_price')
    )

    retail_value = (
        calculate_value(products, 'price')
        +
        calculate_value(variants, 'price')
    )

    stock_units = (
        (products.aggregate(total=Sum('stock'))['total'] or 0)
        +
        (variants.aggregate(total=Sum('stock'))['total'] or 0)
    )

    purchases = PurchaseOrder.objects.filter(
        status__in=['ordered', 'received']
    )

    purchase_total = purchases.aggregate(
        result=Sum('total')
    )['result'] or Decimal('0.00')

    amount_paid = purchases.aggregate(
        result=Sum('amount_paid')
    )['result'] or Decimal('0.00')

    return {
        'inventory_cost': cost_value,
        'retail_value': retail_value,
        'potential_profit': retail_value - cost_value,
        'stock_units': stock_units,
        'supplier_count': Supplier.objects.filter(
            is_active=True
        ).count(),
        'purchase_total': purchase_total,
        'supplier_paid': amount_paid,
        'supplier_due': purchase_total - amount_paid,
        'pending_purchases': purchases.filter(
            status='ordered'
        ).count(),
        'recent_purchases': purchases.select_related(
            'supplier'
        )[:20]
    }
