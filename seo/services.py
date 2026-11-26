from urllib.parse import urljoin

from django.conf import settings
from django.urls import reverse
from django.utils.html import strip_tags

from .models import SEOSettings


def absolute_url(path):

    return urljoin(
        settings.SITE_URL.rstrip('/') + '/',
        str(path).lstrip('/')
    )


def clean_description(value):

    return ' '.join(
        strip_tags(value or '').split()
    )[:160]


def site_metadata():

    config = SEOSettings.objects.first()

    return {
        'title': (
            config.default_title
            if config else
            'EZY Smart Shop | Shop Smart. Live Stylish.'
        ),
        'description': clean_description(
            config.default_description
            if config else
            'Discover fashion, beauty and lifestyle products.'
        ),
        'site_name': (
            config.site_name
            if config else
            'EZY Smart Shop'
        ),
        'google_verification': (
            config.google_verification
            if config else ''
        )
    }


def product_metadata(product):

    return {
        'title': (
            product.meta_title
            or f'{product.name} | EZY Smart Shop'
        )[:250],

        'description': clean_description(
            product.meta_description
            or product.short_description
            or product.description
            or product.name
        ),

        'canonical': absolute_url(
            reverse(
                'products:detail',
                args=[product.slug]
            )
        ),

        'image': (
            absolute_url(product.image.url)
            if product.image else ''
        )
    }
