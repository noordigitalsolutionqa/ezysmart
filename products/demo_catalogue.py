from decimal import Decimal


PREVIEW_PRODUCTS = (
    {
        'sku': 'EZY-DEMO-PREVIEW-001',
        'slug': 'demo-rosewood-anarkali-kurti',
        'name': 'Rosewood Anarkali Kurti',
        'category': ('kurtis', 'Kurtis'),
        'price': Decimal('1499.00'),
        'photo': 'images/demo-products/rosewood-kurti.webp',
        'description': 'Dusty rose cotton, a subtly embroidered bodice and a gently flared silhouette.',
    },
    {
        'sku': 'EZY-DEMO-PREVIEW-002',
        'slug': 'demo-ivory-pearl-drop-earrings',
        'name': 'Ivory Pearl Drop Earrings',
        'category': ('jewellery', 'Jewellery'),
        'price': Decimal('599.00'),
        'photo': 'images/demo-products/ivory-pearl-earrings.webp',
        'description': 'Ivory baroque-style pearl drops on delicate gold-tone hooks.',
    },
    {
        'sku': 'EZY-DEMO-PREVIEW-003',
        'slug': 'demo-cocoa-mini-shoulder-bag',
        'name': 'Cocoa Mini Shoulder Bag',
        'category': ('handbags', 'Handbags'),
        'price': Decimal('1799.00'),
        'photo': 'images/demo-products/cocoa-shoulder-bag.webp',
        'description': 'A compact chocolate-brown shoulder bag with a pebbled finish and brushed gold-tone details.',
    },
    {
        'sku': 'EZY-DEMO-PREVIEW-004',
        'slug': 'demo-sage-linen-co-ord-set',
        'name': 'Sage Linen Co-ord Set',
        'category': ('co-ord-sets', 'Co-ord Sets'),
        'price': Decimal('2299.00'),
        'photo': 'images/demo-products/sage-linen-coord.webp',
        'description': 'A soft sage button-front shirt paired with matching wide-leg trousers.',
    },
)

PREVIEW_PHOTOS = {(item['sku'], item['slug']): item['photo'] for item in PREVIEW_PRODUCTS}


# AQSA own-stock shop design samples. These assets are original vector
# illustrations of possible garments, not photography or actual inventory.
# The real images must be supplied/generated for each verified SKU before sale.
AQSA_SAMPLE_PHOTOS = {
    (f'AQSA-SAMPLE-{number:03d}', f'aqsa-sample-{number:03d}'):
    f'images/aqsa-samples/{number:03d}.svg'
    for number in range(1, 21)
}
PREVIEW_PHOTOS.update(AQSA_SAMPLE_PHOTOS)
