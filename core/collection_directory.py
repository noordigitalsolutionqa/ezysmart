from django.db.models import Count, Q
from django.shortcuts import render

from products.models import Category


def collection_directory(request):

    categories = Category.objects.filter(

        is_active=True

    ).annotate(

        available_products=Count(

            "products",

            filter=Q(
                products__is_active=True
            ),

            distinct=True

        )

    ).filter(

        available_products__gt=0

    ).order_by("name")

    return render(

        request,

        "core/collection_directory.html",

        {
            "collections": categories
        }

    )

