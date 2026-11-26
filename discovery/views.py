import re

from django.shortcuts import render
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from django.db.models import Count
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required

from products.models import (
    Category,
    Brand,
    ProductVariant
)

from .models import SearchLog

from .services import (
    normalize_query,
    search_products,
    apply_filters,
    trending_searches,
    recently_viewed,
    recommended_products
)


@require_GET
@never_cache
def search(request):

    query = normalize_query(
        request.GET.get('q', '')
    )

    products = apply_filters(
        search_products(query),
        request.GET
    )

    paginator = Paginator(products, 24)

    page = paginator.get_page(
        request.GET.get('page', 1)
    )

    if query:

        history = request.session.get(
            'search_history', []
        )

        history = [
            item for item in history
            if item.lower() != query.lower()
        ]

        history.insert(0, query)

        request.session['search_history'] = history[:10]

        # Log only ordinary catalogue keywords.
        # Exclude email addresses, phone-like strings
        # and long numeric identifiers.

        safe_query = (
            len(query) <= 80
            and '@' not in query
            and not re.search(r'\d{7,}', query)
            and re.fullmatch(
                r'[\w\s-]+',
                query
            )
        )

        if (
            safe_query
            and not request.GET.get('page')
            and request.session.get(
                'last_logged_search'
            ) != query.lower()
        ):

            pass  # Raw search logging disabled

            request.session[
                'last_logged_search'
            ] = query.lower()

    params = request.GET.copy()
    params.pop('page', None)

    variants = ProductVariant.objects.filter(
        is_active=True,
        product__is_active=True,
        product__category__is_active=True
    )

    return render(
        request,
        'discovery/search.html',
        {
            'query': query,
            'page_obj': page,
            'products': page.object_list,
            'total_results': paginator.count,
            'categories': Category.objects.filter(
                is_active=True
            ),
            'brands': Brand.objects.filter(
                is_active=True
            ),
            'colours': variants.exclude(
                color=''
            ).values_list(
                'color', flat=True
            ).order_by('color').distinct()[:100],
            'sizes': variants.exclude(
                size=''
            ).values_list(
                'size', flat=True
            ).order_by('size').distinct()[:100],
            'trending': trending_searches(),
            'history': request.session.get(
                'search_history', []
            ),
            'recent_products': recently_viewed(request),
            'recommendations': recommended_products(request),
            'filters': request.GET,
            'pagination_query': params.urlencode()
        }
    )


@require_GET
def autocomplete(request):

    query = normalize_query(
        request.GET.get('q', '')
    )

    if len(query) < 2:
        return JsonResponse({'results': []})

    from django.urls import reverse

    results = []

    for product in search_products(query)[:8]:

        results.append({
            'name': product.name,
            'price': str(product.price),
            'url': reverse(
                'products:detail',
                args=[product.slug]
            )
        })

    return JsonResponse({'results': results})


@staff_member_required
@permission_required(
    'discovery.view_searchlog',
    raise_exception=True
)
@never_cache
def analytics(request):

    popular = SearchLog.objects.values(
        'query'
    ).annotate(
        total=Count('id')
    ).order_by('-total')[:30]

    missing = SearchLog.objects.filter(
        result_count=0
    ).values(
        'query'
    ).annotate(
        total=Count('id')
    ).order_by('-total')[:30]

    return render(
        request,
        'discovery/analytics.html',
        {
            'popular': popular,
            'missing': missing,
            'total_searches': SearchLog.objects.count(),
            'zero_results': SearchLog.objects.filter(
                result_count=0
            ).count()
        }
    )
