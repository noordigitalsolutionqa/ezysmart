from django import template

from discovery.services import (
    recently_viewed,
    similar_products,
    recommended_products
)

register = template.Library()


@register.inclusion_tag(
    'discovery/recommendations.html',
    takes_context=True
)
def discovery_recommendations(context, product=None):

    request = context['request']

    if product:

        recommendations = similar_products(product)

        heading = 'You May Also Like'

    else:

        recommendations = recommended_products(request)

        heading = 'Recommended For You'

    return {
        'heading': heading,
        'recommendations': recommendations,
        'recent_products': recently_viewed(
            request,
            exclude=product.pk if product else None
        )
    }
