from django.shortcuts import render
from products.models import Category, Product


def home(request):
    context = {
        'categories': Category.objects.filter(
            is_active=True
        ),
        'featured_products': Product.objects.filter(
            is_active=True,
            is_featured=True
        )[:12],
        'new_arrivals': Product.objects.filter(
            is_active=True,
            is_new_arrival=True
        )[:12],
    }

    return render(
        request,
        'core/home.html',
        context
    )
