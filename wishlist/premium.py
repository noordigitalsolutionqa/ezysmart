from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.cache import never_cache

from wishlist.models import WishlistItem


@login_required
@never_cache
def premium_wishlist(request):

    items = WishlistItem.objects.filter(
        user=request.user
    ).select_related(
        "product",
        "product__category",
        "product__brand"
    ).prefetch_related(
        "product__variants"
    ).order_by("-pk")

    favourites = []

    for item in items:

        product = item.product

        variants = list(product.variants.all())

        has_variants = bool(variants)

        available_variants = [
            variant
            for variant in variants
            if variant.is_active
            and variant.stock > 0
        ]

        available = (
            product.is_active
            and product.category.is_active
            and (
                bool(available_variants)
                if has_variants
                else product.stock > 0
            )
        )

        minimum_price = (
            min(
                variant.price
                for variant in available_variants
            )
            if available_variants
            else None
        )

        favourites.append({

            "item": item,

            "product": product,

            "has_variants": has_variants,

            "available": available,

            "minimum_price": minimum_price,

            "visible": (
                product.is_active
                and product.category.is_active
            )

        })

    return render(
        request,
        "wishlist/premium.html",
        {
            "favourites": favourites,
            "wishlist_count": len(favourites),
            "available_count": sum(
                item["available"]
                for item in favourites
            )
        }
    )
