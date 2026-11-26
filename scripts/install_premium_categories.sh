#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/premium-categories-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r core config templates static "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p static/css
mkdir -p static/images/categories
mkdir -p templates/components
mkdir -p templates/core
mkdir -p media/fashion-library/categories

cat > core/premium_categories.py <<'PY'
from pathlib import Path
from urllib.parse import urlencode

from django.conf import settings
from django.db.models import Count, Q
from django.shortcuts import render
from django.urls import reverse
from django.templatetags.static import static

from PIL import Image

from products.models import Category, Product

from core.image_registry import (
    load_image_registry,
    is_approved_image
)


CATEGORY_ORDER = [
    "kurtis",
    "sarees",
    "salwar-suits",
    "western-wear",
    "co-ord-sets",
    "dresses",
    "handbags",
    "jewellery",
    "footwear",
    "beauty-and-makeup",
    "hair-accessories",
    "nightwear",
]


CATEGORY_LABELS = {
    "kurtis": "Kurtis",
    "sarees": "Sarees",
    "salwar-suits": "Ethnic Wear",
    "western-wear": "Western",
    "co-ord-sets": "Co-ords",
    "dresses": "Dresses",
    "handbags": "Bags",
    "jewellery": "Jewellery",
    "footwear": "Shoes",
    "beauty-and-makeup": "Beauty",
    "hair-accessories": "Accessories",
    "nightwear": "Nightwear",
}


def local_category_photo(slug):

    if slug not in CATEGORY_ORDER:
        return ""

    for extension in ("jpg", "jpeg", "png", "webp"):

        relative = (
            f"fashion-library/categories/"
            f"{slug}.{extension}"
        )

        path = Path(settings.MEDIA_ROOT) / relative

        if not path.is_file():
            continue

        try:

            with Image.open(path) as image:

                if image.format not in {
                    "JPEG", "PNG", "WEBP"
                }:
                    continue

                if min(image.size) < 400:
                    continue

                if image.width * image.height > 20_000_000:
                    continue

                image.verify()

            return (
                settings.MEDIA_URL.rstrip("/")
                + "/"
                + relative
            )

        except (
            OSError,
            ValueError,
            Image.DecompressionBombError
        ):
            continue

    return ""


def get_premium_categories():

    registry = load_image_registry()

    categories = Category.objects.filter(
        is_active=True
    ).annotate(
        product_count=Count(
            "products",
            filter=Q(products__is_active=True)
        )
    ).filter(
        product_count__gt=0
    )

    products = Product.objects.filter(
        is_active=True,
        category__is_active=True,
        pk__in=[
            int(key)
            for key in registry
            if key.isdigit()
        ]
    ).order_by(
        "-is_featured",
        "-created_at"
    )

    approved_photos = {}

    for product in products:

        if product.category_id in approved_photos:
            continue

        if is_approved_image(product, registry):

            approved_photos[
                product.category_id
            ] = product.image.url

    result = []

    shop = reverse("products:list")

    for category in categories:

        photo = (
            local_category_photo(category.slug)
            or approved_photos.get(category.pk, "")
        )

        illustration = (
            category.slug
            if category.slug in CATEGORY_ORDER
            else "default"
        )

        result.append({

            "name": category.name,

            "label": CATEGORY_LABELS.get(
                category.slug,
                category.name
            ),

            "slug": category.slug,

            "count": category.product_count,

            "image": photo or static(
                f"images/categories/{illustration}.svg"
            ),

            "has_photo": bool(photo),

            "url": shop + "?" + urlencode({
                "category": category.slug
            })

        })

    order = {
        slug: index
        for index, slug in enumerate(CATEGORY_ORDER)
    }

    result.sort(
        key=lambda item: (
            order.get(item["slug"], 999),
            item["name"]
        )
    )

    return result


def premium_category_context(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    return {
        "premium_visual_categories":
            get_premium_categories()
    }


def collection_directory(request):

    return render(
        request,
        "core/collections.html",
        {
            "collections": get_premium_categories()
        }
    )
PY

# Generate original category illustrations.

python - <<'PY'
from pathlib import Path

folder = Path("static/images/categories")

icons = {

    "kurtis":
        '<path d="M85 48 L60 65 L40 120 L65 135 '
        'L78 105 L70 210 H170 L162 105 L175 135 '
        'L200 120 L180 65 L155 48 '
        'Q120 75 85 48Z"/>'
        '<path d="M120 75 V150"/>',

    "sarees":
        '<path d="M105 35 Q140 45 150 75 '
        'L170 215 H70 L100 95 Z"/>'
        '<path d="M105 35 L160 130 L85 200"/>'
        '<path d="M115 110 L135 215"/>',

    "salwar-suits":
        '<path d="M90 40 L60 60 L45 115 '
        'L70 125 L85 95 L75 160 H165 '
        'L155 95 L170 125 L195 115 L180 60 '
        'L150 40 Q120 65 90 40Z"/>'
        '<path d="M90 160 L85 220 H110 '
        'L120 175 L130 220 H155 L150 160"/>',

    "western-wear":
        '<path d="M90 45 L45 75 L65 120 '
        'L85 105 V200 H155 V105 L175 120 '
        'L195 75 L150 45 Q120 75 90 45Z"/>',

    "co-ord-sets":
        '<path d="M90 35 L60 55 L45 95 '
        'L70 110 L85 85 V120 H155 V85 '
        'L170 110 L195 95 L180 55 L150 35 '
        'Q120 55 90 35Z"/>'
        '<path d="M85 140 H155 L170 220 H135 '
        'L120 165 L105 220 H70 Z"/>',

    "dresses":
        '<path d="M95 40 H145 L150 90 '
        'L190 215 H50 L90 90 Z"/>'
        '<path d="M90 90 H150"/>',

    "handbags":
        '<rect x="50" y="95" width="140" '
        'height="115" rx="15"/>'
        '<path d="M85 95 V70 Q120 20 155 70 V95"/>'
        '<path d="M105 135 H135 V160 H105Z"/>',

    "jewellery":
        '<path d="M45 65 Q120 215 195 65"/>'
        '<path d="M65 75 Q120 175 175 75"/>'
        '<path d="M120 145 L145 180 '
        'L120 210 L95 180 Z"/>',

    "footwear":
        '<path d="M45 175 Q75 175 100 125 '
        'L140 65 L170 80 L155 155 '
        'Q185 175 200 180 L200 205 H45 Z"/>'
        '<path d="M155 155 L165 205"/>',

    "beauty-and-makeup":
        '<rect x="55" y="110" width="55" '
        'height="100" rx="5"/>'
        '<path d="M65 110 V70 L100 40 V110"/>'
        '<rect x="135" y="90" width="50" '
        'height="120" rx="8"/>'
        '<rect x="145" y="65" width="30" '
        'height="25"/>',

    "hair-accessories":
        '<path d="M120 120 Q30 30 45 120 '
        'Q30 210 120 120Z"/>'
        '<path d="M120 120 Q210 30 195 120 '
        'Q210 210 120 120Z"/>'
        '<circle cx="120" cy="120" r="20"/>',

    "nightwear":
        '<path d="M85 40 L55 65 L40 110 '
        'L65 125 L80 100 V155 H160 V100 '
        'L175 125 L200 110 L185 65 L155 40 '
        'L120 80 Z"/>'
        '<path d="M120 80 V155"/>'
        '<path d="M80 175 H160 L170 220 '
        'H135 L120 195 L105 220 H70 Z"/>',

    "default":
        '<rect x="60" y="90" width="120" '
        'height="120" rx="15"/>'
        '<path d="M90 90 V65 Q120 30 150 65 V90"/>',

}

for slug, drawing in icons.items():

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 240 240">

<rect width="240" height="240"
      fill="#F0E5DA"/>

<circle cx="120" cy="120" r="106"
        fill="#F7F1EB"/>

<g fill="#DCC7B1"
   stroke="#80654C"
   stroke-width="3"
   stroke-linejoin="round"
   stroke-linecap="round">

{drawing}

</g>

</svg>
"""

    (folder / f"{slug}.svg").write_text(svg)

print("Original category illustrations generated:", len(icons))
PY

cat > templates/components/premium_categories.html <<'HTML'
{% if premium_visual_categories %}

<section class="ezy-collection-section">

    <div class="ezy-collection-heading">

        <div>
            <span class="ezy-collection-eyebrow">
                FIND YOUR STYLE
            </span>

            <h2>Shop by Category</h2>
        </div>

        <a href="{% url 'collection_directory' %}">
            View All →
        </a>

    </div>

    <div class="ezy-collection-strip">

        {% for category in premium_visual_categories %}

        <a class="ezy-collection-item"
           href="{{ category.url }}">

            <div class="ezy-collection-thumbnail
                        {% if category.has_photo %}has-photo{% endif %}">

                <img src="{{ category.image }}"
                     alt=""
                     loading="lazy"
                     width="160"
                     height="160">

            </div>

            <strong>{{ category.label }}</strong>

        </a>

        {% endfor %}

    </div>

</section>

{% endif %}
HTML

cat > templates/core/collections.html <<'HTML'
{% extends 'base.html' %}

{% block title %}
Collections | EZY Smart Shop
{% endblock %}

{% block content %}

<div class="ezy-container">

    <section class="ezy-collections-intro">

        <span>THE EZY STYLE EDIT</span>

        <h1>Discover Your Style.</h1>

        <p>
            Explore fashion, beauty and everyday essentials.
        </p>

        <span lang="ar" dir="rtl">
            اكتشفي أناقتك
        </span>

    </section>

    <div class="ezy-collection-grid">

        {% for category in collections %}

        <a class="ezy-collection-card"
           href="{{ category.url }}">

            <div class="ezy-collection-card-photo
                        {% if category.has_photo %}has-photo{% endif %}">

                <img src="{{ category.image }}"
                     alt=""
                     loading="lazy">

            </div>

            <div class="ezy-collection-card-info">

                <div>
                    <h2>{{ category.name }}</h2>

                    <p>{{ category.count }} products</p>
                </div>

                <span aria-hidden="true">→</span>

            </div>

        </a>

        {% empty %}

        <p>New collections are coming soon.</p>

        {% endfor %}

    </div>

</div>

{% endblock %}
HTML

cat > static/css/premium-categories.css <<'CSS'

.ezy-collection-section {
    margin: 24px 0;
    min-width: 0;
}

.ezy-collection-heading {
    display: flex;
    align-items: end;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 15px;
}

.ezy-collection-eyebrow {
    font-size: 9px;
    letter-spacing: 1.8px;
    font-weight: 700;
    color: #80654C;
}

.ezy-collection-heading h2 {
    font-size: 22px;
    letter-spacing: -.6px;
    margin: 5px 0 0;
    color: #171717;
}

.ezy-collection-heading a {
    color: #74604A;
    font-size: 11px;
    font-weight: 600;
    text-decoration: none;
    white-space: nowrap;
}

.ezy-collection-strip {
    display: flex;
    gap: 15px;
    overflow-x: auto;
    scrollbar-width: none;
    scroll-snap-type: x proximity;
    padding: 5px 2px 12px;
}

.ezy-collection-strip::-webkit-scrollbar {
    display: none;
}

.ezy-collection-item {
    flex: 0 0 92px;
    text-align: center;
    color: #171717;
    text-decoration: none;
    scroll-snap-align: start;
}

.ezy-collection-thumbnail {
    width: 86px;
    height: 86px;
    margin: 0 auto 9px;
    border-radius: 50%;
    background: #F0E5DA;
    overflow: hidden;
    border: 1px solid #E5D5C5;
}

.ezy-collection-thumbnail img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.ezy-collection-thumbnail.has-photo img {
    object-fit: cover;
}

.ezy-collection-item strong {
    display: block;
    font-size: 11px;
    line-height: 1.4;
    font-weight: 600;
}

.ezy-collections-intro {
    text-align: center;
    padding: 36px 15px;
    margin: 16px 0 24px;
    background: #F0E5DA;
    border-radius: 14px;
}

.ezy-collections-intro h1 {
    font-family: Georgia, serif;
    font-size: clamp(30px, 5vw, 52px);
    font-weight: 400;
    letter-spacing: -1px;
    margin: 10px 0;
    color: #171717;
}

.ezy-collections-intro span {
    font-size: 11px;
    color: #80654C;
    letter-spacing: 1.5px;
}

.ezy-collections-intro p {
    font-size: 13px;
    color: #65584C;
    line-height: 1.6;
}

.ezy-collection-grid {
    display: grid;
    grid-template-columns: repeat(4,minmax(0,1fr));
    gap: 18px;
    margin-bottom: 35px;
}

.ezy-collection-card {
    display: block;
    overflow: hidden;
    border-radius: 12px;
    background: white;
    border: 1px solid #EBE5DF;
    text-decoration: none;
    color: #171717;
}

.ezy-collection-card-photo {
    aspect-ratio: 4 / 5;
    background: #F0E5DA;
}

.ezy-collection-card-photo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}

.ezy-collection-card-photo.has-photo img {
    object-fit: cover;
}

.ezy-collection-card-info {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 13px;
}

.ezy-collection-card-info h2 {
    font-size: 15px;
    margin: 0 0 5px;
}

.ezy-collection-card-info p {
    font-size: 11px;
    color: #746E68;
    margin: 0;
}

.ezy-collection-card-info > span {
    font-size: 18px;
    color: #80654C;
}

@media(max-width:1024px) {

    .ezy-collection-grid {
        grid-template-columns: repeat(3,minmax(0,1fr));
    }

}

@media(max-width:767px) {

    .ezy-collection-heading h2 {
        font-size: 19px;
    }

    .ezy-collection-strip {
        gap: 12px;
    }

    .ezy-collection-item {
        flex-basis: 70px;
    }

    .ezy-collection-thumbnail {
        width: 64px;
        height: 64px;
    }

    .ezy-collection-item strong {
        font-size: 10px;
    }

    .ezy-collection-grid {
        grid-template-columns: repeat(2,minmax(0,1fr));
        gap: 12px;
    }

    .ezy-collection-card-info {
        padding: 10px;
    }

    .ezy-collection-card-info h2 {
        font-size: 13px;
    }

    .ezy-collections-intro {
        padding: 25px 12px;
    }

}

CSS

python - <<'PY'
from pathlib import Path
import re
import hashlib

home = Path("templates/core/home.html")
base = Path("templates/base.html")
settings = Path("config/settings.py")
urls = Path("config/urls.py")

home_text = home.read_text()
base_text = base.read_text()
settings_text = settings.read_text()
urls_text = urls.read_text()

include = (
    "{% include "
    "'components/premium_categories.html' %}"
)

if include not in home_text:

    pattern = (
        r"{%\s*include\s+['\"]components/"
        r"(?:visual_categories|fashion_categories|"
        r"category_navigation|premium_categories)"
        r"\.html['\"]\s*%}"
    )

    matches = list(re.finditer(pattern, home_text))

    if len(matches) != 1:

        raise SystemExit(
            "Category template structure differs. "
            "Existing homepage preserved. "
            "Send: cat templates/core/home.html"
        )

    home_text = re.sub(
        pattern,
        include,
        home_text,
        count=1
    )

if "</head>" not in base_text:

    raise SystemExit(
        "Base template head missing."
    )

processor = (
    "core.premium_categories.premium_category_context"
)

if processor not in settings_text:

    settings_text += """

# Premium collection navigation
TEMPLATES[0]["OPTIONS"]["context_processors"] += [
    "core.premium_categories.premium_category_context"
]

"""

if 'name="collection_directory"' not in urls_text:

    urls_text += """

from django.urls import path
from core.premium_categories import collection_directory

urlpatterns += [
    path(
        "collections/",
        collection_directory,
        name="collection_directory"
    ),
]

"""

compile(settings_text, str(settings), "exec")
compile(urls_text, str(urls), "exec")

css = Path("static/css/premium-categories.css")

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

base_text = re.sub(
    r'<link\b[^>]*premium-categories\.css[^>]*>',
    "",
    base_text,
    flags=re.I | re.S
)

link = (
    '<link rel="stylesheet" href="'
    "{% static 'css/premium-categories.css' %}"
    f'?v={version}">'
)

base_text = base_text.replace(
    "</head>",
    link + "\n</head>",
    1
)

settings.write_text(settings_text)
urls.write_text(urls_text)
home.write_text(home_text)
base.write_text(base_text)

print("Premium collection navigation activated.")
print("CSS version:", version)

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py shell <<'PY'
from django.test import Client
from django.test.utils import setup_test_environment
from django.urls import reverse

setup_test_environment()

client = Client(HTTP_HOST="localhost")

home = client.get("/")

assert home.status_code == 200

categories = home.context.get(
    "premium_visual_categories", []
)

if categories:

    assert b"ezy-collection-strip" in home.content

print("\nCATEGORY VERIFICATION")
print("=" * 50)

for category in categories:

    print(
        category["name"],
        "| Products:", category["count"],
        "|",
        "PHOTO" if category["has_photo"]
        else "ILLUSTRATION"
    )

print("Visible categories:", len(categories))

directory = client.get(
    reverse("collection_directory")
)

assert directory.status_code == 200

assert b"ezy-collection-grid" in directory.content

print("PASS: Collection directory")

for url in ["/shop/", "/search/", "/cart/"]:

    response = client.get(url)

    assert response.status_code == 200, url

    print("PASS:", url)

print("PASS: Premium category navigation")
PY

python manage.py test

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PREMIUM COLLECTIONS INSTALLED"
echo "========================================"
echo ""
echo "New page: /collections/"
echo ""
echo "Category photo directory:"
echo "$HOME/ezy-smart-shop/media/fashion-library/categories"
echo ""
echo "Installation completed."

