import re

from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from orders.models import Order

from .models import (
    BusinessProfile,
    InvoiceSequence,
    Invoice,
    InvoiceItem
)

from .tax import calculate_gst


def financial_year():

    today = timezone.localdate()

    start = today.year if today.month >= 4 else today.year - 1

    return f'{str(start)[-2:]}{str(start + 1)[-2:]}'


@transaction.atomic
def issue_invoice(order_id, actor):

    if not actor.has_perm('accounting.add_invoice'):
        raise ValueError('Access denied.')

    order = Order.objects.select_for_update().get(
        pk=order_id
    )

    existing = Invoice.objects.filter(order=order).first()

    if existing:
        return existing

    if order.status != 'packed':
        raise ValueError('Order must be packed before invoicing.')

    if order.payment_method == 'upi' and order.payment_status != 'paid':
        raise ValueError('UPI payment must be verified.')

    business = BusinessProfile.objects.filter(
        gst_enabled=True
    ).first()

    if not business:
        raise ValueError('GST billing is disabled.')

    if not re.fullmatch(
        r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][A-Z0-9]Z[A-Z0-9]',
        business.gstin
    ):
        raise ValueError('Invalid GSTIN format.')

    if business.gstin[:2] != business.state_code:
        raise ValueError('GSTIN and state code do not match.')

    if not business.legal_name or not business.address:
        raise ValueError('Complete the registered business details.')

    if order.country.strip().lower() != 'india':
        raise ValueError('International invoices are unsupported.')

    if order.shipping_charge != 0 or order.discount != 0:
        raise ValueError(
            'Shipping and discount tax allocation require review.'
        )

    if order.state.strip().lower() != business.state.strip().lower():
        raise ValueError(
            'Interstate invoice issuance requires verified place-of-supply support.'
        )

    interstate = False

    prepared = []

    totals = {
        'taxable_value': Decimal('0.00'),
        'cgst': Decimal('0.00'),
        'sgst': Decimal('0.00'),
        'igst': Decimal('0.00'),
        'total': Decimal('0.00')
    }

    for item in order.items.all():

        if item.gst_rate is None:
            raise ValueError(
                f'GST rate missing for {item.product_name}.'
            )

        if not re.fullmatch(r'[0-9]{4,8}', item.hsn_code):
            raise ValueError(
                f'HSN classification missing for {item.product_name}.'
            )

        tax = calculate_gst(
            item.total,
            item.gst_rate,
            interstate
        )

        prepared.append({
            'description': item.product_name,
            'sku': item.sku,
            'hsn_code': item.hsn_code,
            'quantity': item.quantity,
            'unit_price': item.price,
            'gst_rate': item.gst_rate,
            **tax
        })

        for key in totals:
            totals[key] += tax[key]

    if not prepared:
        raise ValueError('Order contains no items.')

    if totals['total'] != order.total:
        raise ValueError('Invoice total does not match order total.')

    fy = financial_year()

    sequence, _ = InvoiceSequence.objects.get_or_create(
        financial_year=fy
    )

    InvoiceSequence.objects.filter(
        pk=sequence.pk
    ).update(
        last_number=F('last_number') + 1
    )

    sequence.refresh_from_db()

    number = f'EZY/{fy}/{sequence.last_number:05d}'

    if len(number) > 16:
        raise ValueError('Invoice sequence limit exceeded.')

    address = ', '.join(
        value for value in [
            order.address_line1,
            order.address_line2,
            order.city,
            order.district,
            order.state,
            order.pincode
        ] if value
    )

    invoice = Invoice.objects.create(
        order=order,
        number=number,
        financial_year=fy,
        seller_name=business.legal_name,
        seller_gstin=business.gstin,
        seller_address=business.address,
        seller_state=business.state,
        seller_state_code=business.state_code,
        customer_name=order.full_name,
        customer_address=address,
        place_of_supply=order.state,
        taxable_value=totals['taxable_value'],
        cgst=totals['cgst'],
        sgst=totals['sgst'],
        igst=totals['igst'],
        shipping_charge=order.shipping_charge,
        grand_total=order.total,
        issued_by=actor
    )

    InvoiceItem.objects.bulk_create([
        InvoiceItem(invoice=invoice, **item)
        for item in prepared
    ])

    return invoice
