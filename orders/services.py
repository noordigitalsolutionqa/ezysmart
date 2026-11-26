from decimal import Decimal

from django.db import transaction
from django.db.models import F

from products.models import Product, ProductVariant
from shipping.services import calculate_shipping

from .models import Order, OrderItem


@transaction.atomic
def create_order(user, address, cart, token, note='', payment_method='cod', coupon_code=None):

    existing = Order.objects.filter(
        user=user,
        checkout_token=token
    ).first()

    if existing:
        return existing


    if payment_method not in ('cod', 'upi'):
        raise ValueError('Invalid payment method.')

    if payment_method == 'upi':
        from payments.models import PaymentSettings

        if not PaymentSettings.objects.filter(
            upi_enabled=True
        ).exclude(upi_id='').exists():
            raise ValueError('UPI payments are unavailable.')

    if address.user_id != user.pk:
        raise ValueError('Invalid delivery address.')

    address.full_clean()

    raw_items = list(cart.cart.values())

    if not raw_items:
        raise ValueError('Your shopping bag is empty.')

    subtotal = Decimal('0.00')
    prepared_items = []

    for item in raw_items:

        product = Product.objects.select_for_update().filter(
            pk=item['product_id'],
            is_active=True,
            category__is_active=True
        ).first()

        if not product:
            raise ValueError('A product is no longer available.')

        quantity = int(item['quantity'])

        if quantity < 1:
            raise ValueError('Invalid product quantity.')

        variant = None

        if item.get('variant_id'):

            variant = ProductVariant.objects.select_for_update().filter(
                pk=item['variant_id'],
                product=product,
                is_active=True
            ).first()

            if not variant:
                raise ValueError('Selected variant unavailable.')

        elif product.variants.exists():
            raise ValueError('Please select a product variant.')

        inventory = variant if variant else product
        price = inventory.price

        updated = type(inventory).objects.filter(
            pk=inventory.pk,
            stock__gte=quantity
        ).update(
            stock=F('stock') - quantity
        )

        if updated != 1:
            raise ValueError(
                f'Insufficient stock for {product.name}.'
            )

        total = price * quantity
        subtotal += total

        prepared_items.append({
            'product': product,
            'variant': variant,
            'product_name': product.name,
            'hsn_code': product.hsn_code,
            'gst_rate': product.gst_rate,
            'unit_cost_snapshot': inventory.cost_price,

            'sku': inventory.sku,
            'size': variant.size if variant else '',
            'color': variant.color if variant else '',
            'price': price,
            'quantity': quantity,
            'total': total
        })

    shipping = calculate_shipping(address, subtotal)

    if payment_method == 'cod' and not shipping['cod_available']:
        raise ValueError('Cash on Delivery is unavailable.')


    coupon = None
    discount = Decimal('0.00')

    if coupon_code:

        from django.contrib.auth import get_user_model
        from marketing.services import calculate_discount
        from accounting.models import BusinessProfile

        if BusinessProfile.objects.filter(
            gst_enabled=True
        ).exists():

            raise ValueError(
                'Coupons require GST discount allocation support.'
            )

        get_user_model().objects.select_for_update().get(
            pk=user.pk
        )

        coupon, discount = calculate_discount(
            coupon_code,
            user,
            prepared_items,
            lock=True
        )

    final_total = subtotal + shipping['charge'] - discount

    if final_total < 0:
        raise ValueError('Invalid order total.')

    if payment_method == 'upi' and final_total == 0:
        raise ValueError('Select COD for zero-value orders.')

    order = Order.objects.create(
        user=user,
        checkout_token=token,
        full_name=address.full_name,
        email=user.email,
        phone=address.phone,
        address_line1=address.address_line1,
        address_line2=address.address_line2,
        landmark=address.landmark,
        city=address.city,
        district=address.district,
        state=address.state,
        pincode=address.pincode,
        country=address.country,
        subtotal=subtotal,
        shipping_charge=shipping['charge'],
        discount=discount,
        total=final_total,
        payment_method=payment_method,
        payment_status='unpaid',
        customer_note=note
    )

    OrderItem.objects.bulk_create([
        OrderItem(order=order, **item)
        for item in prepared_items
    ])


    from inventory.models import StockMovement
    from .models import OrderEvent

    for item in prepared_items:
        StockMovement.objects.create(
            product=item['product'],
            variant=item['variant'],
            movement_type='sale',
            quantity=-item['quantity'],
            reference=order.order_number,
            performed_by=user
        )

    OrderEvent.objects.create(
        order=order,
        new_status='pending',
        note='Customer placed order.',
        performed_by=user
    )


    if coupon:

        from marketing.models import CouponRedemption

        CouponRedemption.objects.create(
            coupon=coupon,
            user=user,
            order=order,
            code_snapshot=coupon.code,
            discount=discount
        )

    return order
