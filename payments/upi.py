from urllib.parse import urlencode, quote
from io import BytesIO

import qrcode


def generate_upi_uri(merchant, order):

    parameters = {
        'pa': merchant.upi_id,
        'pn': merchant.merchant_name,
        'am': format(order.total, '.2f'),
        'cu': 'INR',
        'tr': order.order_number,
        'tn': f'Order {order.order_number}'
    }

    return 'upi://pay?' + urlencode(
        parameters,
        quote_via=quote
    )


def generate_qr(uri):

    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )

    qr.add_data(uri)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color='black',
        back_color='white'
    )

    buffer = BytesIO()
    image.save(buffer, format='PNG')

    return buffer.getvalue()
