from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from products.models import Product
from .models import WishlistItem


@login_required
def detail(request):

    items = WishlistItem.objects.filter(
        user=request.user,
        product__is_active=True,
        product__category__is_active=True
    ).select_related('product', 'product__category')

    return render(request, 'wishlist/detail.html', {
        'items': items
    })


@login_required
@require_POST
def add(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk,
        is_active=True,
        category__is_active=True
    )

    WishlistItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    messages.success(request, 'Added to your wishlist.')

    return redirect('wishlist:detail')


@login_required
@require_POST
def remove(request, pk):

    WishlistItem.objects.filter(
        user=request.user,
        product_id=pk
    ).delete()

    messages.success(request, 'Removed from your wishlist.')

    return redirect('wishlist:detail')
