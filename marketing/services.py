from decimal import Decimal, ROUND_HALF_UP

from django.utils import timezone

from orders.models import Order

from .models import Coupon


def calculate_discount(code, user, items, lock=False):

    if not user.is_authenticated:
        raise ValueError('Sign in to use coupons.')

    code = code.strip().upper()

    coupons = Coupon.objects.all()

    if lock:
        coupons = coupons.select_for_update()

    coupon = coupons.filter(
        code=code,
        is_active=True
    ).first()

    if not coupon:
        raise ValueError('Invalid or inactive coupon.')

    now = timezone.now()

    if now < coupon.starts_at:
        raise ValueError('This offer has not started.')

    if now >= coupon.expires_at:
        raise ValueError('This coupon has expired.')

    redemptions = coupon.redemptions.all()

    if (
        coupon.usage_limit is not None
        and redemptions.count() >= coupon.usage_limit
    ):
        raise ValueError('Coupon usage limit reached.')

    if redemptions.filter(
        user=user
    ).count() >= coupon.per_customer_limit:

        raise ValueError(
            'You have already used this coupon.'
        )

    if coupon.first_order_only:

        if Order.objects.filter(
            user=user
        ).exclude(
            status='cancelled'
        ).exists():

            raise ValueError(
                'This offer is available for first orders only.'
            )

    category_ids = set(
        coupon.categories.values_list('id', flat=True)
    )

    product_ids = set(
        coupon.products.values_list('id', flat=True)
    )

    subtotal = Decimal('0.00')
    eligible_total = Decimal('0.00')

    for item in items:

        product = item['product']
        line_total = Decimal(str(item['total']))

        if line_total < 0:
            raise ValueError('Invalid order amount.')

        subtotal += line_total

        unrestricted = not category_ids and not product_ids

        eligible = (
            unrestricted
            or product.pk in product_ids
            or product.category_id in category_ids
        )

        if eligible:
            eligible_total += line_total

    if subtotal < coupon.minimum_purchase:

        raise ValueError(
            f'Minimum purchase is ₹{coupon.minimum_purchase}.'
        )

    if eligible_total <= 0:
        raise ValueError('No eligible products in your bag.')

    if coupon.discount_type == 'percentage':

        if not 0 < coupon.discount_value <= 100:
            raise ValueError('Invalid discount configuration.')

        discount = (
            eligible_total * coupon.discount_value
            / Decimal('100')
        )

    elif coupon.discount_type == 'fixed':

        discount = coupon.discount_value

    else:
        raise ValueError('Unsupported discount type.')

    if coupon.maximum_discount is not None:

        discount = min(
            discount,
            coupon.maximum_discount
        )

    discount = min(discount, eligible_total)

    discount = discount.quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP
    )

    if discount <= 0:
        raise ValueError('No discount available.')

    return coupon, discount
