import json

from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

from seo.services import (
    site_metadata,
    product_metadata,
    absolute_url
)

from seo.structured_data import product_schema

register = template.Library()


@register.inclusion_tag(
    'seo/head.html',
    takes_context=True
)
def seo_head(context):

    request = context['request']

    data = site_metadata()

    match = request.resolver_match

    view_name = match.view_name if match else ''

    indexable = (
        view_name in (
            'home',
            'products:list',
            'products:detail'
        )
        and not request.GET
    )

    data['canonical'] = (
        absolute_url(request.path)
        if indexable else ''
    )

    data['robots'] = (
        'index, follow'
        if (
            settings.SEO_INDEXING_ENABLED
            and indexable
        )
        else 'noindex, follow'
    )

    product = context.get('product')

    if product and view_name == 'products:detail':

        data.update(
            product_metadata(product)
        )

    return data


@register.simple_tag
def product_jsonld(product):

    content = json.dumps(
        product_schema(product),
        ensure_ascii=True
    )

    content = (
        content.replace('<', '\\u003c')
        .replace('>', '\\u003e')
        .replace('&', '\\u0026')
    )

    return mark_safe(
        '<script type="application/ld+json">'
        + content
        + '</script>'
    )
