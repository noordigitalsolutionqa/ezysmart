from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from products.models import Product
from .cart import Cart


def detail(request):
    cart = Cart(request)
    items = list(cart)

    return render(request, 'cart/detail.html', {
        'items': items,
        'subtotal': cart.total(),
        'savings': cart.savings(),
        'item_count': len(cart)
    })


@require_POST
def add(request, pk):

    product = get_object_or_404(
        Product,
        pk=pk,
        is_active=True,
        category__is_active=True
    )

    variant = None
    variant_id = request.POST.get('variant')

    if variant_id:
        if not variant_id.isdigit():
            messages.error(request, 'Invalid variant.')
            return redirect('products:detail', slug=product.slug)

        variant = get_object_or_404(
            product.variants,
            pk=variant_id,
            is_active=True
        )

    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            raise ValueError('Quantity must be at least 1.')

        Cart(request).add(
            product,
            quantity=quantity,
            variant=variant
        )

        messages.success(request, 'Product added to your bag.')

    except (ValueError, TypeError) as error:
        messages.error(request, str(error))
        return redirect('products:detail', slug=product.slug)

    if request.POST.get("buy_now") == "1":
        return redirect("orders:checkout")

    return redirect('cart:detail')


@require_POST
def update(request, key):

    cart = Cart(request)

    item = next(
        (i for i in cart if i['key'] == key),
        None
    )

    if item:
        try:
            quantity = int(request.POST.get('quantity', 1))
            if quantity < 1:
                raise ValueError('Quantity must be at least 1.')

            cart.add(
                item['product'],
                quantity=quantity,
                variant=item['variant'],
                replace=True
            )

            messages.success(request, 'Shopping bag updated.')

        except (ValueError, TypeError) as error:
            messages.error(request, str(error))

    return redirect('cart:detail')


@require_POST
def remove(request, key):
    Cart(request).remove(key)
    messages.success(request, 'Product removed.')
    return redirect('cart:detail')
