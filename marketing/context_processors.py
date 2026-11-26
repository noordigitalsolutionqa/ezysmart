from decimal import Decimal

from django.utils import timezone

from cart.cart import Cart

from .models import Banner
from .services import calculate_discount


def promotions(request):

    now = timezone.now()

    banners = Banner.objects.filter(
        is_active=True,
        starts_at__lte=now,
        expires_at__gt=now
    )[:5]

    return {
        'active_banners': banners
    }


def coupon_summary(request):

    code = request.session.get('coupon_code')

    result = {
        'applied_coupon': None,
        'coupon_discount': Decimal('0.00'),
        'discounted_subtotal': None
    }

    if not code or not request.user.is_authenticated:
        return result

    if request.resolver_match is None:
        return result

    if request.resolver_match.namespace not in (
        'cart', 'orders'
    ):
        return result

    try:

        items = list(Cart(request))

        coupon, discount = calculate_discount(
            code,
            request.user,
            items
        )

        subtotal = sum(
            (item['total'] for item in items),
            Decimal('0.00')
        )

        result.update({
            'applied_coupon': coupon,
            'coupon_discount': discount,
            'discounted_subtotal': subtotal - discount
        })

    except ValueError:

        request.session.pop('coupon_code', None)

    return result
