from payments.models import PaymentSettings
import uuid

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, OperationalError
from django.views.decorators.http import require_http_methods

from accounts.models import Address
from cart.cart import Cart
from shipping.services import calculate_shipping

from .models import Order
from .services import create_order


@login_required
@require_http_methods(['GET', 'POST'])
def checkout(request):

    cart = Cart(request)

    if request.method == 'POST':

        submitted_token = request.POST.get('token', '')

        try:
            token = uuid.UUID(submitted_token)
        except ValueError:
            messages.error(request, 'Invalid checkout session.')
            return redirect('orders:checkout')

        existing = Order.objects.filter(
            user=request.user,
            checkout_token=token
        ).first()

        if existing:
            return redirect(
                'orders:success',
                number=existing.order_number
            )

        if submitted_token != request.session.get('checkout_token'):
            messages.error(request, 'Checkout expired. Please try again.')
            return redirect('orders:checkout')

        address_id = request.POST.get('address', '')

        if not address_id.isdigit():
            messages.error(request, 'Select a delivery address.')
            return redirect('orders:checkout')

        address = get_object_or_404(
            Address,
            pk=address_id,
            user=request.user
        )

        try:
            order = create_order(
                request.user,
                address,
                cart,
                token,
                request.POST.get('note', '')[:1000],
                payment_method=request.POST.get('payment_method', 'cod'),
                coupon_code=request.session.get('coupon_code')
            )

        except (ValueError, ValidationError) as error:
            messages.error(request, str(error))
            return redirect('cart:detail')

        except (IntegrityError, OperationalError):

            existing = Order.objects.filter(
                user=request.user,
                checkout_token=token
            ).first()

            if existing:
                cart.clear()
                request.session.pop('coupon_code', None)
                request.session.pop('checkout_token', None)

                return redirect(
                    'orders:success',
                    number=existing.order_number
                )

            messages.error(request, 'Order could not be processed. Please retry.')
            return redirect('orders:checkout')

        cart.clear()
        request.session.pop('coupon_code', None)
        request.session.pop('checkout_token', None)

        if order.payment_method == 'upi':
            return redirect(
                'payments:upi',
                number=order.order_number
            )

        return redirect(
            'orders:success',
            number=order.order_number
        )

    items = list(cart)

    if not items:
        return redirect('cart:detail')

    if any(not item['available'] for item in items):
        messages.error(request, 'Please review unavailable products.')
        return redirect('cart:detail')

    addresses = request.user.addresses.all()

    if not addresses.exists():
        messages.info(request, 'Add a delivery address before checkout.')
        return redirect('accounts:address_add')

    subtotal = cart.total()

    options = []

    for address in addresses:

        try:
            shipping = calculate_shipping(address, subtotal)

            options.append({
                'address': address,
                'shipping': shipping,
                'total': subtotal + shipping['charge']
            })

        except ValueError:
            continue

    token = request.session.get('checkout_token')

    if not token:
        token = str(uuid.uuid4())
        request.session['checkout_token'] = token

    return render(request, 'orders/checkout.html', {
        'items': items,
        'options': options,
        'subtotal': subtotal,
        'token': token,
        'upi_enabled': PaymentSettings.objects.filter(
            upi_enabled=True
        ).exclude(upi_id='').exists()
    })


@login_required
def success(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user
    )

    return render(request, 'orders/success.html', {
        'order': order
    })


@login_required
def history(request):

    orders = request.user.orders.all()

    return render(request, 'orders/history.html', {
        'orders': orders
    })


@login_required
def detail(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user
    )

    return render(request, 'orders/detail.html', {
        'order': order
    })


from django.views.decorators.http import require_POST
from .lifecycle import change_status, request_return


@login_required
@require_POST
def cancel_order(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user
    )

    try:
        change_status(
            order.pk,
            'cancelled',
            request.user,
            note='Customer cancelled order.'
        )

        messages.success(
            request,
            'Your order has been cancelled.'
        )

    except ValueError as error:
        messages.error(request, str(error))

    return redirect('orders:detail', number=number)


@login_required
@require_POST
def return_order(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user
    )

    try:
        request_return(
            order.pk,
            request.user,
            request.POST.get('reason', '')
        )

        messages.success(
            request,
            'Your return request has been submitted.'
        )

    except ValueError as error:
        messages.error(request, str(error))

    return redirect('orders:detail', number=number)


@login_required
def receipt(request, number):

    order = get_object_or_404(
        Order,
        order_number=number,
        user=request.user
    )

    return render(
        request,
        'orders/receipt.html',
        {'order': order}
    )
