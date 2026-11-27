from django import template
from django.templatetags.static import static
from core.image_registry import load_image_registry, is_approved_image
from products.demo_catalogue import PREVIEW_PHOTOS

register = template.Library()


@register.simple_tag
def demo_product_photo(product):
    path = PREVIEW_PHOTOS.get((product.sku, product.slug))
    return static(path) if path else ''


@register.simple_tag
def preview_category_photo(photos, slug):
    return photos.get(slug, {}).get('url', '') if photos else ''


@register.simple_tag(takes_context=True)
def fashion_image(context, product):
    # Product photos are never invented. The design preview uses clearly
    # labelled illustration until licensed, product-accurate photos are uploaded.
    registry = context.render_context.get('ezy_fashion_registry')
    if registry is None:
        registry = load_image_registry()
        context.render_context['ezy_fashion_registry'] = registry
    if is_approved_image(product, registry):
        return product.image.url
    return demo_product_photo(product) or static('images/aqsa-product.svg')
