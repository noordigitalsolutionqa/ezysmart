from products.models import Category, Product

from .image_registry import (
    load_image_registry,
    is_approved_image
)


def homepage_categories(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    registry = load_image_registry()

    categories = Category.objects.filter(
        is_active=True
    ).order_by("name")

    products = Product.objects.filter(
        is_active=True,
        category__is_active=True,
        pk__in=[
            int(key)
            for key in registry
            if key.isdigit()
        ]
    ).select_related(
        "category"
    ).order_by(
        "-is_featured",
        "-created_at"
    )

    photographs = {}

    for product in products:

        if product.category_id in photographs:
            continue

        if is_approved_image(product, registry):

            photographs[product.category_id] = (
                product.image.url
            )

    result = []

    for category in categories:

        result.append({

            "name": category.name,
            "slug": category.slug,
            "image_url": photographs.get(
                category.pk, ""
            )

        })

    return {
        "visual_categories": result
    }
