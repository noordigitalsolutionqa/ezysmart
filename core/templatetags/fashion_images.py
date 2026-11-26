from django import template
from django.templatetags.static import static

from core.image_registry import (
    load_image_registry,
    is_approved_image,
)
from products.demo_catalogue import PREVIEW_PHOTOS

register = template.Library()


@register.simple_tag
def demo_product_photo(product):
    photo = PREVIEW_PHOTOS.get((product.sku, product.slug))
    return static(photo) if photo else ""


@register.simple_tag
def preview_category_photo(photos, slug):
    return photos.get(slug, {}).get('url', '') if photos else ''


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

    return demo_product_photo(product) or static(
        "images/luxury-placeholder.svg"
    )
