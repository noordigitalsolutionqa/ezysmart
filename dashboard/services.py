from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.contrib.auth import get_user_model
from django.utils import timezone

from products.models import Product, Category, ProductVariant
from orders.models import Order, OrderItem, ReturnRequest
from payments.models import PaymentTransaction, Refund


User = get_user_model()


def money_total(queryset, field='total'):
    return queryset.aggregate(
        result=Sum(field)
    )['result'] or Decimal('0.00')


def get_dashboard_data():

    today = timezone.localdate()
    month_start = today.replace(day=1)
    start_date = today - timedelta(days=29)

    orders = Order.objects.all()

    paid_orders = orders.filter(
        payment_status='paid'
    ).exclude(
        status__in=['cancelled', 'returned']
    )

    customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    )

    products = Product.objects.filter(
        is_active=True
    )

    simple_products = products.filter(
        variants__isnull=True
    )

    variants = ProductVariant.objects.filter(
        is_active=True,
        product__is_active=True
    )

    daily_sales = money_total(
        paid_orders.filter(
            created_at__date=today
        )
    )

    monthly_sales = money_total(
        paid_orders.filter(
            created_at__date__gte=month_start,
            created_at__date__lte=today
        )
    )

    chart_rows = paid_orders.filter(
        created_at__date__gte=start_date,
        created_at__date__lte=today
    ).annotate(
        day=TruncDate('created_at')
    ).values(
        'day'
    ).annotate(
        revenue=Sum('total')
    ).order_by('day')

    chart_map = {
        row['day']: float(row['revenue'])
        for row in chart_rows
    }

    chart = []

    for index in range(30):

        day = start_date + timedelta(days=index)

        chart.append({
            'label': day.strftime('%d %b'),
            'value': chart_map.get(day, 0)
        })

    status_counts = {
        row['status']: row['count']
        for row in orders.values('status').annotate(
            count=Count('id')
        )
    }

    order_statuses = [
        {
            'label': label,
            'count': status_counts.get(value, 0)
        }
        for value, label in Order.STATUS_CHOICES
    ]

    best_sellers = OrderItem.objects.filter(
        order__in=paid_orders
    ).values(
        'product_id',
        'product_name'
    ).annotate(
        units=Sum('quantity'),
        revenue=Sum('total')
    ).order_by('-units')[:10]

    return {

        'total_revenue': money_total(paid_orders),
        'daily_sales': daily_sales,
        'monthly_sales': monthly_sales,

        'total_orders': orders.count(),

        'today_orders': orders.filter(
            created_at__date=today
        ).count(),

        'pending_orders': orders.filter(
            status='pending'
        ).count(),

        'delivered_orders': orders.filter(
            status='delivered'
        ).count(),

        'cancelled_orders': orders.filter(
            status='cancelled'
        ).count(),

        'total_customers': customers.count(),

        'new_customers': customers.filter(
            date_joined__date__gte=month_start
        ).count(),

        'total_products': products.count(),

        'total_categories': Category.objects.filter(
            is_active=True
        ).count(),

        'low_stock_count': (
            simple_products.filter(
                stock__gt=0,
                stock__lte=5
            ).count()
            +
            variants.filter(
                stock__gt=0,
                stock__lte=5
            ).count()
        ),

        'out_of_stock_count': (
            simple_products.filter(stock=0).count()
            +
            variants.filter(stock=0).count()
        ),

        'pending_payments': PaymentTransaction.objects.filter(
            status='pending'
        ).count(),

        'upi_revenue': money_total(
            paid_orders.filter(payment_method='upi')
        ),

        'cod_revenue': money_total(
            paid_orders.filter(payment_method='cod')
        ),

        'pending_refunds': Refund.objects.filter(
            status='pending'
        ).count(),

        'completed_refunds': money_total(
            Refund.objects.filter(status='completed'),
            field='amount'
        ),

        'pending_returns': ReturnRequest.objects.exclude(
            status__in=['completed', 'rejected']
        ).count(),

        'recent_orders': orders.select_related(
            'user'
        )[:10],

        'low_stock_products': simple_products.filter(
            stock__lte=5
        ).order_by('stock')[:10],

        'low_stock_variants': variants.filter(
            stock__lte=5
        ).select_related('product').order_by('stock')[:10],

        'best_sellers': best_sellers,
        'order_statuses': order_statuses,
        'sales_chart': chart,

        'today': today
    }
