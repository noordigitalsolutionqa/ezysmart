from django import template
from django.templatetags.static import static

from core.image_registry import (
    load_image_registry,
    is_approved_image,
)

register = template.Library()


@register.simple_tag(takes_context=True)
def fashion_image(context, product):

    registry = context.render_context.get(
        "ezy_fashion_registry"
    )

    if registry is None:

        registry = load_image_registry()

        context.render_context[
            "ezy_fashion_registry"
        ] = registry

    if is_approved_image(product, registry):

        return product.image.url

    return static(
        "images/luxury-placeholder.svg"
    )
