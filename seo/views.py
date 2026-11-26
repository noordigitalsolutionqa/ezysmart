from datetime import timedelta
from xml.etree.ElementTree import Element, SubElement, tostring

from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.shortcuts import render
from django.utils import timezone
from django.db.models import Sum
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required

from products.models import Product
from orders.models import Order

from .models import DailyTraffic, ProductTraffic
from .services import absolute_url


@require_GET
def robots(request):

    if not settings.SEO_INDEXING_ENABLED:

        content = 'User-agent: *\nDisallow: /\n'

    else:

        content = (
            'User-agent: *\n'
            'Disallow: /admin/\n'
            'Disallow: /dashboard/\n'
            'Disallow: /assistant/\n'
            f'Sitemap: {absolute_url("/sitemap.xml")}\n'
        )

    return HttpResponse(
        content,
        content_type='text/plain'
    )


@require_GET
def sitemap(request):

    root = Element(
        'urlset',
        xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'
    )

    def add_url(path, modified=None):

        node = SubElement(root, 'url')

        SubElement(
            node, 'loc'
        ).text = absolute_url(path)

        if modified:

            SubElement(
                node, 'lastmod'
            ).text = modified.date().isoformat()

    if settings.SEO_INDEXING_ENABLED:

        add_url('/')
        add_url(reverse('products:list'))

        products = Product.objects.filter(
            is_active=True,
            category__is_active=True
        ).order_by('pk')[:49000]

        for product in products.iterator():

            add_url(
                reverse(
                    'products:detail',
                    args=[product.slug]
                ),
                product.updated_at
            )

    return HttpResponse(
        tostring(
            root,
            encoding='utf-8',
            xml_declaration=True
        ),
        content_type='application/xml'
    )


@staff_member_required
@permission_required(
    (
        'seo.view_dailytraffic',
        'seo.view_producttraffic',
        'orders.view_order'
    ),
    raise_exception=True
)
@never_cache
def analytics(request):

    today = timezone.localdate()

    start = today - timedelta(days=29)

    traffic = DailyTraffic.objects.filter(
        date__gte=start,
        date__lte=today
    )

    totals = traffic.aggregate(
        page_views=Sum('page_views'),
        sessions=Sum('sessions'),
        product_views=Sum('product_views'),
        search_views=Sum('search_views')
    )

    totals = {
        key: value or 0
        for key, value in totals.items()
    }

    orders = Order.objects.filter(
        created_at__date__gte=start,
        created_at__date__lte=today
    ).exclude(
        status__in=['cancelled', 'returned']
    )

    order_count = orders.count()

    paid_orders = orders.filter(
        payment_status='paid'
    )

    revenue = paid_orders.aggregate(
        total=Sum('total')
    )['total'] or 0

    sessions = totals['sessions']

    conversion = (
        round(order_count / sessions * 100, 2)
        if sessions else None
    )

    popular_products = ProductTraffic.objects.filter(
        date__gte=start,
        date__lte=today
    ).values(
        'product__name'
    ).annotate(
        total_views=Sum('views')
    ).order_by('-total_views')[:20]

    return render(
        request,
        'seo/analytics.html',
        {
            'totals': totals,
            'order_count': order_count,
            'paid_orders': paid_orders.count(),
            'revenue': revenue,
            'conversion': conversion,
            'popular_products': popular_products,
            'daily_traffic': traffic.order_by('-date'),
            'start': start,
            'today': today
        }
    )
