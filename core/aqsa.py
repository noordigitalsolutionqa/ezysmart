"""AQSA standalone catalogue/navigation, with safe demo-order guard."""
from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpResponseForbidden

GROUPS = [
    ("Men", "aqsa-men", ["Thobes", "Jubbas", "Farsi Kurta Sets", "Pathani Suits"]),
    ("Women", "aqsa-women", ["Modest Dresses", "Tunics", "Co-ord Sets", "Jilbabs", "Modest Activewear"]),
    ("Abayas & Pardhas", "aqsa-abayas-pardhas", ["Classic Black", "White Abayas", "Dubai Abayas", "Front Open", "Embroidered", "Printed", "Denim", "Butterfly", "Korean Nida", "Turkish", "Two-Piece", "Zip Front", "Keffiyeh", "Pardhas", "Shrugs"]),
    ("Kaftans", "aqsa-kaftans", ["Irani Kaftans", "Designer Kaftans"]),
    ("Hijabs", "aqsa-hijabs", ["Chiffon", "Georgette", "Jersey", "Cotton", "Satin", "Instant Hijabs"]),
    ("Kids", "aqsa-kids", ["Girls Abayas", "Girls Hijabs", "Boys Thobes", "Kids Kurta Sets"]),
    ("Hajj & Umrah", "aqsa-hajj-umrah", ["Ihram", "Pilgrimage Essentials"]),
    ("Prayer Wear", "aqsa-prayer-wear", ["Prayer Dresses", "Khimars"]),
    ("Accessories", "aqsa-accessories", ["Niqabs", "Inner Caps", "Hijab Magnets", "Hijab Pins", "Sleeve Extenders"]),
    ("Luxury Collection", "aqsa-luxury-collection", ["Bridal Abayas", "Occasion Wear", "Premium Embroidery"]),
    ("Fragrances", "aqsa-fragrances", ["Attars", "Perfumes"]),
    ("Islamic Lifestyle", "aqsa-islamic-lifestyle", ["Prayer Mats", "Tasbih", "Gift Sets"]),
]


def navigation(request):
    items = [{'name': 'New Arrivals', 'query': 'collection=new'}]
    items.extend(
        {'name': name, 'query': urlencode({'category': slug})}
        for name, slug, _ in GROUPS
    )
    items.extend([
        {'name': 'Featured', 'query': 'collection=featured'},
        {'name': 'Sale', 'query': 'collection=sale'},
    ])
    return {'aqsa_navigation': items, 'aqsa_demo_mode': settings.AQSA_DEMO_MODE}


class PreviewNoCheckoutMiddleware:
    """Prevent checkout/payment/order mutation on the temporary demo host."""

    PREFIXES = ('/cart/', '/orders/', '/payments/', '/checkout/')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            settings.AQSA_DEMO_MODE
            and request.method not in ('GET', 'HEAD', 'OPTIONS')
            and request.path.startswith(self.PREFIXES)
        ):
            return HttpResponseForbidden('AQSA preview only. Purchases are disabled.')
        return self.get_response(request)
