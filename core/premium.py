from products.models import Product, Category


def premium_home_data(request):

    match = request.resolver_match

    if not match or match.view_name != 'home':
        return {}

    products = Product.objects.filter(
        is_active=True,
        category__is_active=True
    ).select_related(
        'category',
        'brand'
    ).prefetch_related(
        'variants'
    )

    return {

        'premium_categories':
            Category.objects.filter(
                is_active=True
            ).order_by('name')[:12],

        'premium_featured':
            products.filter(
                is_featured=True
            ).order_by('-created_at')[:8],

        'premium_new_arrivals':
            products.order_by(
                '-is_new_arrival',
                '-created_at'
            )[:8],

        'premium_products':
            products.order_by(
                '-created_at'
            )[:12]

    }
