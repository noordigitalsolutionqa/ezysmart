import re

from urllib.parse import urlencode
from .messages import build_message


def normalize_phone(phone):

    digits = re.sub(r'[^0-9]', '', phone)

    if len(digits) == 10:
        digits = '91' + digits

    if not 8 <= len(digits) <= 15:
        raise ValueError('Invalid phone number.')

    if digits.startswith('0'):
        raise ValueError('Use international phone format.')

    return digits


def order_whatsapp_link(order, event):

    phone = normalize_phone(order.phone)

    subject, message = build_message(order, event)

    query = urlencode({
        'text': subject + '\n\n' + message
    })

    return f'https://wa.me/{phone}?{query}'
