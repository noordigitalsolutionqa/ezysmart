from django.db.models import Avg, Count
from django.urls import reverse

from .services import absolute_url, clean_description


def product_schema(product):

    url = absolute_url(
        reverse(
            'products:detail',
            args=[product.slug]
        )
    )

    data = {
        '@context': 'https://schema.org',
        '@type': 'Product',
        'name': product.name,
        'description': clean_description(
            product.short_description
            or product.description
        ),
        'sku': product.sku,
        'url': url
    }

    if product.image:
        data['image'] = [
            absolute_url(product.image.url)
        ]

    if product.brand:
        data['brand'] = {
            '@type': 'Brand',
            'name': product.brand.name
        }

    variants = product.variants.filter(
        is_active=True
    )

    if product.variants.exists():

        prices = list(
            variants.values_list('price', flat=True)
        )

        if prices:

            data['offers'] = {
                '@type': 'AggregateOffer',
                'priceCurrency': 'INR',
                'lowPrice': str(min(prices)),
                'highPrice': str(max(prices)),
                'offerCount': len(prices),
                'url': url
            }

    else:

        data['offers'] = {
            '@type': 'Offer',
            'url': url,
            'priceCurrency': 'INR',
            'price': str(product.price),
            'availability': (
                'https://schema.org/InStock'
                if product.stock > 0 else
                'https://schema.org/OutOfStock'
            )
        }

    ratings = product.reviews.filter(
        status='approved'
    ).aggregate(
        average=Avg('rating'),
        count=Count('id')
    )

    if ratings['count']:

        data['aggregateRating'] = {
            '@type': 'AggregateRating',
            'ratingValue': round(
                ratings['average'], 2
            ),
            'reviewCount': ratings['count'],
            'bestRating': 5,
            'worstRating': 1
        }

    return data
