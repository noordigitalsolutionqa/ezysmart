from decimal import Decimal
from .models import ShippingZone


def calculate_shipping(address, subtotal):

    if address.country.strip().lower() != 'india':
        raise ValueError('Currently we deliver only within India.')

    zone = ShippingZone.objects.filter(
        state__iexact=address.state.strip()
    ).first()

    if zone is None:
        zone = ShippingZone.objects.filter(
            state='*'
        ).first()

    if not zone or not zone.is_active:
        raise ValueError('Delivery is unavailable for this location.')

    charge = zone.delivery_charge

    if subtotal >= zone.free_delivery_above:
        charge = Decimal('0.00')

    return {
        'zone': zone,
        'charge': charge,
        'cod_available': zone.cod_available,
        'estimated_days': zone.estimated_days
    }
