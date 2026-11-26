#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/fashion-studio-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static core config "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p media/fashion-library/{banners,beauty,co-ord-sets,dresses,footwear,hair-accessories,handbags,jewellery,kurtis,nightwear,salwar-suits,sarees,western-wear}

mkdir -p static/images
mkdir -p docs/image_sourcing
mkdir -p scripts
mkdir -p core/templatetags

touch core/templatetags/__init__.py

cat > static/images/luxury-placeholder.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg"
width="800" height="1000"
viewBox="0 0 800 1000">

<defs>
<linearGradient id="background"
x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#F7F1EB"/>
<stop offset="100%" stop-color="#E8D8C9"/>
</linearGradient>
</defs>

<rect width="800" height="1000"
fill="url(#background)"/>

<rect x="45" y="45"
width="710" height="910"
rx="8" fill="none"
stroke="#B89B78" stroke-width="1"/>

<g fill="none"
stroke="#92785D"
stroke-width="5"
stroke-linecap="round"
stroke-linejoin="round">

<path d="M365 365
C365 310 435 310 435 355
C435 380 400 390 400 415"/>

<path d="M400 415
L230 525
Q210 550 250 550
H550
Q590 550 570 525
Z"/>

</g>

<text x="400" y="650"
text-anchor="middle"
font-family="Georgia,serif"
font-size="48"
letter-spacing="8"
fill="#171717">EZY</text>

<text x="400" y="690"
text-anchor="middle"
font-family="Arial,sans-serif"
font-size="16"
letter-spacing="5"
fill="#74604A">SMART SHOP</text>

<text x="400" y="770"
text-anchor="middle"
font-family="Arial,sans-serif"
font-size="17"
fill="#746E68">Photograph coming soon</text>

</svg>
SVG

cat > core/templatetags/fashion_images.py <<'PY'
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
PY

cat > scripts/fashion_studio.py <<'PY'
import os
import sys
import json

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from products.models import Product

from core.image_registry import (
    load_image_registry,
    is_approved_image
)

registry = load_image_registry()

products = Product.objects.filter(
    is_active=True,
    category__is_active=True
).select_related("category").order_by(
    "category__name",
    "name"
)

report = []

approved = 0

for product in products:

    verified = is_approved_image(
        product,
        registry
    )

    if verified:
        approved += 1

    report.append({

        "id": product.pk,

        "sku": product.sku,

        "name": product.name,

        "category": product.category.name,

        "category_slug": product.category.slug,

        "current_image": str(product.image),

        "approved": verified,

        "suggested_photo_description": (
            f"Professional luxury ecommerce "
            f"studio photograph of {product.name}, "
            f"accurate product colour and material, "
            f"neutral champagne background, "
            f"soft natural lighting, "
            f"premium fashion catalogue, "
            f"portrait 4:5 composition"
        )

    })

output = (
    ROOT
    / "docs/image_sourcing/fashion_catalogue.json"
)

output.write_text(
    json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    )
)

print("\nEZY PROFESSIONAL FASHION STUDIO")
print("=" * 50)
print("Active products:", len(report))
print("Approved photographs:", approved)
print("Photographs required:", len(report)-approved)
print("Catalogue:", output)
PY

cat > static/css/fashion-studio.css <<'CSS'

.ezy-product-photo {
    aspect-ratio: 4 / 5;
    background: #F3EEE8;
    overflow: hidden;
}

.ezy-product-photo img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.ezy-product-photo img[src*="luxury-placeholder"] {
    object-fit: cover;
}

.ezy-gallery-main img {
    background: #F3EEE8;
    object-fit: contain;
}

.ezy-product-card {
    transition:
        transform .18s ease,
        box-shadow .18s ease;
}

@media (hover:hover) {

    .ezy-product-card:hover {
        transform: translateY(-3px);
        box-shadow:
            0 8px 24px rgba(0,0,0,.06);
    }

}

@media(prefers-reduced-motion:reduce) {

    .ezy-product-card {
        transition: none;
    }

}

CSS

python - <<'PY'
from pathlib import Path
import re
import hashlib

card = Path(
    "templates/components/premium_product.html"
)

text = card.read_text()

if "{% load fashion_images %}" not in text:

    text = (
        "{% load fashion_images %}\n"
        + text
    )

if "{% fashion_image product as fashion_photo %}" not in text:

    text = (
        text.replace(
            "{% load fashion_images %}",
            "{% load fashion_images %}\n"
            "{% fashion_image product as fashion_photo %}",
            1
        )
    )

# Replace only the main product image condition.
pattern = (
    r"{%\s*if\s+product\.image\s*%}"
    r"(.*?)"
    r"{%\s*else\s*%}"
    r"(.*?)"
    r"{%\s*endif\s*%}"
)

def replace_image(match):

    first = match.group(1)

    if "product.image.url" not in first:

        return match.group(0)

    return re.sub(
        r"{{\s*product\.image\.url\s*}}",
        "{{ fashion_photo }}",
        first
    )

updated = re.sub(
    pattern,
    replace_image,
    text,
    count=1,
    flags=re.S
)

if updated == text and "{{ fashion_photo }}" not in text:

    raise SystemExit(
        "Product image structure differs. "
        "Original card preserved. "
        "Send premium_product.html for inspection."
    )

card.write_text(updated)

base = Path("templates/base.html")
text = base.read_text()

css = Path("static/css/fashion-studio.css")

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

text = re.sub(
    r'<link\b[^>]*fashion-studio\.css[^>]*>',
    "",
    text,
    flags=re.I | re.S
)

if "</head>" not in text:

    raise SystemExit("Base head marker missing.")

link = (
    '<link rel="stylesheet" href="'
    "{% static 'css/fashion-studio.css' %}"
    f'?v={version}">'
)

text = text.replace(
    "</head>",
    link + "\n</head>",
    1
)

base.write_text(text)

print("Fashion photography system connected.")
PY

python scripts/fashion_studio.py

python manage.py check

python manage.py collectstatic --noinput

python manage.py shell <<'PY'
from django.test import Client

client = Client(HTTP_HOST="localhost")

for url in ["/", "/shop/", "/search/", "/cart/"]:

    response = client.get(url)

    assert response.status_code == 200, url

    assert b"fashion-studio.css?v=" in response.content

    print("PASS:", url)

response = client.get("/shop/")

print(
    "Luxury placeholders rendered:",
    response.content.count(
        b"luxury-placeholder.svg"
    )
)
PY

python manage.py test

echo ""
echo "======================================"
echo " EZY PROFESSIONAL FASHION STUDIO"
echo " INSTALLATION COMPLETED"
echo "======================================"
echo ""
echo "Existing photographs preserved."
echo "Unapproved premium card images hidden."
echo "Fashion catalogue generated."
echo ""

