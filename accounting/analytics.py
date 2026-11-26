from decimal import Decimal

from django.db.models import Sum, F
from django.utils import timezone

from orders.models import Order, OrderItem
from procurement.models import PurchaseOrder
from payments.models import Refund

from .models import Invoice, Expense


def total(queryset, field):

    return queryset.aggregate(
        result=Sum(field)
    )['result'] or Decimal('0.00')


def accounting_summary():

    today = timezone.localdate()
    month_start = today.replace(day=1)

    sales = Order.objects.filter(
        payment_status='paid'
    ).exclude(
        status__in=['cancelled', 'returned']
    )

    items = OrderItem.objects.filter(
        order__in=sales
    )

    known_cost_items = items.filter(
        unit_cost_snapshot__isnull=False
    )

    cost_of_goods = total(
        known_cost_items,
        F('unit_cost_snapshot') * F('quantity')
    )

    merchandise_sales = total(
        known_cost_items,
        'total'
    )

    expenses = Expense.objects.all()

    purchases = PurchaseOrder.objects.filter(
        status__in=['ordered', 'received']
    )

    invoices = Invoice.objects.all()

    return {
        'verified_sales': total(sales, 'total'),
        'known_cost_sales': merchandise_sales,
        'cost_of_goods': cost_of_goods,

        'estimated_margin': (
            merchandise_sales - cost_of_goods
        ),

        'missing_cost_items': items.filter(
            unit_cost_snapshot__isnull=True
        ).count(),

        'total_expenses': total(expenses, 'amount'),

        'monthly_expenses': total(
            expenses.filter(
                expense_date__gte=month_start,
                expense_date__lte=today
            ),
            'amount'
        ),

        'purchase_value': total(purchases, 'total'),

        'supplier_due': (
            total(purchases, 'total')
            - total(purchases, 'amount_paid')
        ),

        'refunds': total(
            Refund.objects.filter(status='completed'),
            'amount'
        ),

        'invoice_count': invoices.count(),

        'taxable_sales': total(invoices, 'taxable_value'),

        'cgst_total': total(invoices, 'cgst'),
        'sgst_total': total(invoices, 'sgst'),
        'igst_total': total(invoices, 'igst'),

        'recent_expenses': expenses.select_related(
            'category'
        )[:15],

        'recent_invoices': invoices.select_related(
            'order'
        )[:15]
    }
