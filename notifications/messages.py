EVENT_TEMPLATES = {

    'order_created': (
        'Your EZY SMART SHOP order is received',
        'Thank you for shopping with us. '
        'Your order has been successfully received.'
    ),

    'payment_confirmed': (
        'Payment successfully confirmed',
        'Your order payment has been verified.'
    ),

    'confirmed': (
        'Your order is confirmed',
        'We have confirmed your order and will prepare it shortly.'
    ),

    'processing': (
        'Your order is being prepared',
        'Our team is preparing your products.'
    ),

    'packed': (
        'Your order is packed',
        'Your products are packed and ready for dispatch.'
    ),

    'shipped': (
        'Your order has been shipped',
        'Your order is on its way.'
    ),

    'out_for_delivery': (
        'Your order is out for delivery',
        'Your package is out for delivery.'
    ),

    'delivered': (
        'Your order has been delivered',
        'Thank you for shopping with Ezy Smart Shop.'
    ),

    'cancelled': (
        'Your order has been cancelled',
        'Your order has been cancelled.'
    ),

    'returned': (
        'Your order return is completed',
        'Your order return has been processed.'
    ),

    'refund_confirmed': (
        'Your refund has been recorded',
        'Our team has recorded your completed refund.'
    )
}


def build_message(order, event):

    if event not in EVENT_TEMPLATES:
        raise ValueError('Unsupported notification event.')

    subject, introduction = EVENT_TEMPLATES[event]

    lines = [
        f'Hello {order.full_name},',
        '',
        introduction,
        '',
        f'Order Number: {order.order_number}',
        f'Order Total: INR {order.total:.2f}',
        f'Order Status: {order.get_status_display()}',
        f'Payment Status: {order.get_payment_status_display()}'
    ]

    if event in ('shipped', 'out_for_delivery'):

        if order.courier_name:
            lines.append(
                f'Courier: {order.courier_name}'
            )

        if order.tracking_number:
            lines.append(
                f'Tracking Number: {order.tracking_number}'
            )

    lines.extend([
        '',
        'Thank you,',
        'EZY SMART SHOP',
        'Shop Smart. Live Stylish.'
    ])

    return subject, '\n'.join(lines)
