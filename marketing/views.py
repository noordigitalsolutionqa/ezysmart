from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from cart.cart import Cart

from .services import calculate_discount


@login_required
@require_POST
def apply_coupon(request):

    code = request.POST.get(
        'code', ''
    ).strip().upper()

    if not code or len(code) > 40:

        messages.error(
            request,
            'Enter a valid coupon code.'
        )

        return redirect('cart:detail')

    try:

        items = list(Cart(request))

        coupon, discount = calculate_discount(
            code,
            request.user,
            items
        )

        request.session['coupon_code'] = coupon.code

        messages.success(
            request,
            f'Coupon applied. Estimated savings: ₹{discount}'
        )

    except ValueError as error:

        request.session.pop('coupon_code', None)

        messages.error(request, str(error))

    return redirect('cart:detail')


@require_POST
def remove_coupon(request):

    request.session.pop('coupon_code', None)

    messages.success(request, 'Coupon removed.')

    return redirect('cart:detail')
