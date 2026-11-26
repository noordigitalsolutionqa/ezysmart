from decimal import Decimal, ROUND_HALF_UP


def money(value):

    return Decimal(str(value)).quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP
    )


def calculate_gst(gross_amount, rate, interstate):

    gross = money(gross_amount)
    rate = Decimal(str(rate))

    if not rate.is_finite() or rate < 0 or rate > 100:
        raise ValueError('Invalid GST rate.')

    if gross < 0:
        raise ValueError('Invalid taxable amount.')

    taxable = money(
        gross * Decimal('100') /
        (Decimal('100') + rate)
    )

    tax = gross - taxable

    cgst = Decimal('0.00')
    sgst = Decimal('0.00')
    igst = Decimal('0.00')

    if interstate:

        igst = tax

    else:

        cgst = money(tax / 2)
        sgst = tax - cgst

    return {
        'taxable_value': taxable,
        'cgst': cgst,
        'sgst': sgst,
        'igst': igst,
        'total': gross
    }
