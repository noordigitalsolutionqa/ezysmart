from decimal import Decimal, InvalidOperation

from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, render

from .models import Product, Category

AQSA_SCOPE = Q(category__slug__startswith='aqsa-') | Q(category__parent__slug__startswith='aqsa-')


def product_list(request):
    products = Product.objects.filter(
        AQSA_SCOPE, is_active=True, category__is_active=True
    ).select_related('category', 'brand').distinct()
    categories = Category.objects.filter(
        slug__startswith='aqsa-', parent__isnull=True, is_active=True
    ).order_by('name')

    query = request.GET.get('q', '').strip()[:120]
    category = request.GET.get('category', '').strip()
    sort = request.GET.get('sort', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query)
        )
    if category:
        products = products.filter(
            Q(category__slug=category) | Q(category__parent__slug=category)
        )
    for value, lookup in ((min_price, 'price__gte'), (max_price, 'price__lte')):
        if value:
            try:
                amount = Decimal(value)
                if amount.is_finite() and amount >= 0:
                    products = products.filter(**{lookup: amount})
            except (InvalidOperation, ValueError):
                pass

    if request.GET.get('stock') == '1':
        products = products.filter(Q(stock__gt=0) | Q(variants__stock__gt=0)).distinct()

    collection = request.GET.get('collection', '')
    if collection == 'new':
        products = products.filter(is_new_arrival=True)
    elif collection == 'featured':
        products = products.filter(is_featured=True)
    elif collection == 'sale':
        products = products.filter(mrp__gt=F('price'))

    sorts = {'price_low': 'price', 'price_high': '-price', 'newest': '-created_at', 'name': 'name'}
    products = products.order_by(sorts.get(sort, '-created_at'), 'pk')
    page = Paginator(products, 24).get_page(request.GET.get('page'))

    return render(request, 'products/list.html', {
        'products': page, 'page_obj': page, 'categories': categories,
        'query': query, 'selected_category': category, 'sort': sort,
        'min_price': min_price, 'max_price': max_price,
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.filter(AQSA_SCOPE).select_related('category', 'brand'),
        slug=slug, is_active=True, category__is_active=True
    )
    related = Product.objects.filter(
        AQSA_SCOPE, category=product.category, is_active=True
    ).exclude(pk=product.pk).distinct()[:4]
    variants = product.variants.filter(is_active=True)
    has_variants = variants.exists()
    return render(request, 'products/detail.html', {
        'product': product, 'related_products': related,
        'variants': variants, 'has_variants': has_variants,
        'can_purchase': (
            variants.filter(stock__gt=0).exists() if has_variants
            else product.stock > 0
        ),
    })
