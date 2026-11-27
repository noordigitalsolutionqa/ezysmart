from django.db.models import Q
from products.models import Product, Category


def aqsa_scope():
    return Q(category__slug__startswith='aqsa-') | Q(category__parent__slug__startswith='aqsa-')


def premium_home_data(request):
    match = request.resolver_match
    if not match or match.view_name != 'home':
        return {}
    products = Product.objects.filter(
        aqsa_scope(), is_active=True, category__is_active=True
    ).select_related('category', 'brand').prefetch_related('variants').distinct()
    return {
        'premium_categories': Category.objects.filter(
            slug__startswith='aqsa-', parent__isnull=True, is_active=True
        ).order_by('name'),
        'premium_featured': products.filter(is_featured=True).order_by('-created_at')[:8],
        'premium_new_arrivals': products.order_by('-is_new_arrival', '-created_at')[:8],
        'premium_products': products.order_by('-created_at')[:12],
    }
