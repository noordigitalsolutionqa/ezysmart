from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.core.paginator import Paginator
from decimal import Decimal, InvalidOperation
from .models import Product, Category


def product_list(request):
    products = Product.objects.filter(
        is_active=True,
        category__is_active=True
    ).select_related('category', 'brand')

    categories = Category.objects.filter(is_active=True)

    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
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
        products = products.filter(Q(category__slug=category) | Q(category__parent__slug=category))

    for value, lookup in [
        (min_price, 'price__gte'),
        (max_price, 'price__lte')
    ]:
        if value:
            try:
                amount = Decimal(value)
                if amount.is_finite() and amount >= 0:
                    products = products.filter(**{lookup: amount})
            except (InvalidOperation, ValueError):
                pass

    collection = request.GET.get('collection', '')
    if collection == 'new':
        products = products.filter(is_new_arrival=True)
    elif collection == 'featured':
        products = products.filter(is_featured=True)
    elif collection == 'sale':
        from django.db.models import F
        products = products.filter(mrp__gt=F('price'))

    sorting = {
        'price_low': 'price',
        'price_high': '-price',
        'newest': '-created_at',
        'name': 'name',
    }

    products = products.order_by(
        sorting.get(sort, '-created_at'), 'pk'
    )

    paginator = Paginator(products, 24)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'products/list.html', {
        'products': page,
        'page_obj': page,
        'categories': categories,
        'query': query,
        'selected_category': category,
        'sort': sort,
        'min_price': min_price,
        'max_price': max_price,
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category', 'brand'),
        slug=slug,
        is_active=True,
        category__is_active=True
    )

    related = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(pk=product.pk)[:4]

    return render(request, 'products/detail.html', {
        'product': product,
        'related_products': related,
        'variants': product.variants.filter(is_active=True),
        'has_variants': product.variants.exists(),
        'can_purchase': (
            product.variants.filter(
                is_active=True,
                stock__gt=0
            ).exists()
            if product.variants.exists()
            else product.stock > 0
        ),

    })
