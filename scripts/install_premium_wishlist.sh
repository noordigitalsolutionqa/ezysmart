#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/premium-wishlist-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r wishlist templates static "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p templates/wishlist
mkdir -p static/css
mkdir -p scripts

cat > wishlist/premium.py <<'PY'
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.cache import never_cache

from wishlist.models import WishlistItem


@login_required
@never_cache
def premium_wishlist(request):

    items = WishlistItem.objects.filter(
        user=request.user
    ).select_related(
        "product",
        "product__category",
        "product__brand"
    ).prefetch_related(
        "product__variants"
    ).order_by("-pk")

    favourites = []

    for item in items:

        product = item.product

        variants = list(product.variants.all())

        has_variants = bool(variants)

        available_variants = [
            variant
            for variant in variants
            if variant.is_active
            and variant.stock > 0
        ]

        available = (
            product.is_active
            and product.category.is_active
            and (
                bool(available_variants)
                if has_variants
                else product.stock > 0
            )
        )

        minimum_price = (
            min(
                variant.price
                for variant in available_variants
            )
            if available_variants
            else None
        )

        favourites.append({

            "item": item,

            "product": product,

            "has_variants": has_variants,

            "available": available,

            "minimum_price": minimum_price,

            "visible": (
                product.is_active
                and product.category.is_active
            )

        })

    return render(
        request,
        "wishlist/premium.html",
        {
            "favourites": favourites,
            "wishlist_count": len(favourites),
            "available_count": sum(
                item["available"]
                for item in favourites
            )
        }
    )
PY

cat > templates/wishlist/premium.html <<'HTML'
{% extends 'base.html' %}
{% load static fashion_images %}

{% block title %}
My Favourites | EZY Smart Shop
{% endblock %}

{% block content %}

<div class="ezy-container luxe-wishlist-page">

    <section class="luxe-wishlist-heading">

        <span class="luxe-wishlist-eyebrow">
            YOUR PERSONAL COLLECTION
        </span>

        <h1>My Favourites.</h1>

        <p>
            Save the styles you love.
            Make them yours whenever you're ready.
        </p>

        <span class="luxe-wishlist-arabic"
              lang="ar"
              dir="rtl">
            اختياراتك المفضلة
        </span>

    </section>

    {% if favourites %}

    <div class="luxe-wishlist-summary">

        <div>

            <strong>{{ wishlist_count }}</strong>

            <span>Saved items</span>

        </div>

        <div>

            <strong>{{ available_count }}</strong>

            <span>Available now</span>

        </div>

        <a href="{% url 'products:list' %}">
            Continue Shopping →
        </a>

    </div>

    <div class="luxe-wishlist-grid">

        {% for entry in favourites %}

        {% with product=entry.product %}

        {% fashion_image product as photo %}

        <article class="luxe-saved-card">

            <div class="luxe-saved-photo">

                {% if entry.visible %}

                <a href="{% url 'products:detail' product.slug %}">

                    <img src="{{ photo }}"
                         alt="{{ product.name }}"
                         loading="lazy">

                </a>

                {% else %}

                <img src="{{ photo }}"
                     alt="{{ product.name }}"
                     loading="lazy">

                {% endif %}

                <form method="post"
                      action="{% url 'wishlist:remove' product.pk %}"
                      class="luxe-remove-favourite">

                    {% csrf_token %}

                    <button type="submit"
                            aria-label="Remove {{ product.name }} from favourites">

                        {% include 'components/icon.html' with name='heart' %}

                    </button>

                </form>

                {% if not entry.available %}

                <span class="luxe-saved-badge">

                    Unavailable

                </span>

                {% elif not entry.has_variants and product.discount_percentage > 0 %}

                <span class="luxe-saved-badge">

                    {{ product.discount_percentage }}% OFF

                </span>

                {% endif %}

            </div>

            <div class="luxe-saved-info">

                <span class="luxe-saved-category">

                    {{ product.category.name }}

                </span>

                {% if entry.visible %}

                <a class="luxe-saved-name"
                   href="{% url 'products:detail' product.slug %}">

                    {{ product.name }}

                </a>

                {% else %}

                <span class="luxe-saved-name">

                    {{ product.name }}

                </span>

                {% endif %}

                <div class="luxe-saved-price">

                    {% if entry.has_variants %}

                        {% if entry.available %}

                        <small>From</small>

                        <strong>
                            ₹{{ entry.minimum_price }}
                        </strong>

                        {% else %}

                        <span>Price unavailable</span>

                        {% endif %}

                    {% else %}

                        <strong>₹{{ product.price }}</strong>

                        {% if product.mrp > product.price %}

                        <del>₹{{ product.mrp }}</del>

                        {% endif %}

                    {% endif %}

                </div>

                <span class="luxe-saved-stock
                    {% if not entry.available %}
                        unavailable
                    {% endif %}">

                    {% if entry.available %}

                        In stock

                    {% else %}

                        Currently unavailable

                    {% endif %}

                </span>

                {% if entry.available %}

                    {% if entry.has_variants %}

                    <a class="luxe-saved-action"
                       href="{% url 'products:detail' product.slug %}">

                        Choose Options

                    </a>

                    {% else %}

                    <form method="post"
                          action="{% url 'cart:add' product.pk %}">

                        {% csrf_token %}

                        <input type="hidden"
                               name="quantity"
                               value="1">

                        <button type="submit"
                                class="luxe-saved-action">

                            {% include 'components/icon.html' with name='bag' %}

                            Add to Bag

                        </button>

                    </form>

                    {% endif %}

                {% else %}

                <button class="luxe-saved-action"
                        type="button"
                        disabled>

                    Unavailable

                </button>

                {% endif %}

            </div>

        </article>

        {% endwith %}

        {% endfor %}

    </div>

    {% else %}

    <section class="luxe-wishlist-empty">

        <div class="luxe-empty-heart">

            {% include 'components/icon.html' with name='heart' %}

        </div>

        <span class="luxe-wishlist-eyebrow">

            THE THINGS YOU LOVE

        </span>

        <h2>Your favourites start here.</h2>

        <p>

            Discover beautiful fashion and save
            your favourite pieces in one place.

        </p>

        <a href="{% url 'products:list' %}"
           class="luxe-empty-button">

            Discover Collection →

        </a>

    </section>

    {% endif %}

</div>

{% endblock %}
HTML

cat > static/css/premium-wishlist.css <<'CSS'

.luxe-wishlist-page {
    padding-bottom: 35px;
}

.luxe-wishlist-heading {
    text-align: center;
    background: linear-gradient(
        120deg,
        #EADDD0,
        #F6EFE8
    );
    border-radius: 14px;
    padding: 35px 20px;
    margin: 15px 0 20px;
}

.luxe-wishlist-eyebrow {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #80654C;
}

.luxe-wishlist-heading h1 {
    font-family: Georgia, serif;
    font-size: clamp(30px,5vw,48px);
    font-weight: 400;
    letter-spacing: -1px;
    margin: 12px 0;
    color: #171717;
}

.luxe-wishlist-heading p {
    font-size: 13px;
    line-height: 1.6;
    color: #65584C;
}

.luxe-wishlist-arabic {
    font-size: 14px;
    color: #80654C;
}

.luxe-wishlist-summary {
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 20px;
    padding: 14px;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 10px;
}

.luxe-wishlist-summary div {
    display: flex;
    flex-direction: column;
    gap: 5px;
}

.luxe-wishlist-summary strong {
    font-size: 22px;
    color: #171717;
}

.luxe-wishlist-summary span {
    font-size: 11px;
    color: #746E68;
}

.luxe-wishlist-summary a {
    margin-left: auto;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    color: #80654C;
}

.luxe-wishlist-grid {
    display: grid;
    grid-template-columns:
        repeat(4,minmax(0,1fr));
    gap: 16px;
}

.luxe-saved-card {
    display: flex;
    flex-direction: column;
    min-width: 0;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    overflow: hidden;
}

.luxe-saved-photo {
    position: relative;
    aspect-ratio: 4 / 5;
    background: #F3EEE8;
}

.luxe-saved-photo > a {
    display: block;
    width: 100%;
    height: 100%;
}

.luxe-saved-photo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}

.luxe-remove-favourite {
    position: absolute;
    top: 9px;
    right: 9px;
    margin: 0;
}

.luxe-remove-favourite button {
    display: grid;
    place-items: center;
    width: 40px;
    height: 40px;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 50%;
    color: #171717;
    cursor: pointer;
}

.luxe-remove-favourite svg {
    width: 19px;
    height: 19px;
    fill: #171717;
}

.luxe-saved-badge {
    position: absolute;
    top: 10px;
    left: 10px;
    background: #171717;
    color: #FFFFFF;
    padding: 5px 7px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 600;
}

.luxe-saved-info {
    display: flex;
    flex-direction: column;
    flex: 1;
    padding: 13px;
}

.luxe-saved-category {
    display: block;
    font-size: 10px;
    color: #80654C;
    margin-bottom: 6px;
}

.luxe-saved-name {
    display: block;
    min-height: 38px;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.45;
    color: #171717;
    text-decoration: none;
    overflow-wrap: anywhere;
}

.luxe-saved-price {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    margin: 10px 0;
}

.luxe-saved-price strong {
    font-size: 17px;
    color: #171717;
}

.luxe-saved-price del,
.luxe-saved-price small,
.luxe-saved-price > span {
    font-size: 11px;
    color: #746E68;
}

.luxe-saved-stock {
    display: block;
    font-size: 11px;
    color: #387056;
    margin-bottom: 13px;
}

.luxe-saved-stock.unavailable {
    color: #746E68;
}

.luxe-saved-info form {
    margin-top: auto;
    margin-bottom: 0;
}

.luxe-saved-action {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    width: 100%;
    min-height: 44px;
    box-sizing: border-box;
    margin-top: auto;
    padding: 10px 7px;
    border: 0;
    border-radius: 7px;
    background: #171717;
    color: #FFFFFF;
    text-decoration: none;
    text-align: center;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
}

.luxe-saved-action svg {
    width: 16px;
    height: 16px;
}

.luxe-saved-action:disabled {
    background: #EDE7E1;
    color: #746E68;
    cursor: not-allowed;
}

.luxe-wishlist-empty {
    text-align: center;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 14px;
    padding: 45px 20px;
}

.luxe-empty-heart {
    display: grid;
    place-items: center;
    width: 90px;
    height: 90px;
    margin: 0 auto 25px;
    background: #F0E5DA;
    border-radius: 50%;
    color: #80654C;
}

.luxe-empty-heart svg {
    width: 38px;
    height: 38px;
}

.luxe-wishlist-empty h2 {
    font-family: Georgia, serif;
    font-weight: 400;
    font-size: 28px;
    color: #171717;
}

.luxe-wishlist-empty p {
    max-width: 340px;
    margin: 15px auto 25px;
    color: #746E68;
    font-size: 13px;
    line-height: 1.7;
}

.luxe-empty-button {
    display: inline-block;
    background: #171717;
    color: #FFFFFF;
    text-decoration: none;
    padding: 14px 22px;
    border-radius: 8px;
    font-size: 13px;
}

@media(max-width:1024px) {

    .luxe-wishlist-grid {
        grid-template-columns:
            repeat(3,minmax(0,1fr));
    }

}

@media(max-width:767px) {

    .luxe-wishlist-grid {
        grid-template-columns:
            repeat(2,minmax(0,1fr));
        gap: 10px;
    }

    .luxe-wishlist-heading {
        padding: 25px 12px;
    }

    .luxe-wishlist-summary {
        gap: 13px;
        padding: 12px;
    }

    .luxe-wishlist-summary strong {
        font-size: 19px;
    }

    .luxe-wishlist-summary a {
        font-size: 10px;
    }

    .luxe-saved-info {
        padding: 10px;
    }

    .luxe-saved-name {
        font-size: 12px;
    }

    .luxe-saved-price strong {
        font-size: 15px;
    }

    .luxe-saved-action {
        font-size: 11px;
    }

    .luxe-saved-badge {
        font-size: 9px;
    }

}

CSS

python - <<'PY'
from pathlib import Path
import re
import hashlib

urls = Path("wishlist/urls.py")
base = Path("templates/base.html")

urls_text = urls.read_text()
base_text = base.read_text()

if "premium_wishlist" not in urls_text:

    pattern = (
        r'path\(\s*["\']["\']\s*,'
        r'\s*[\w.]+\s*,'
        r'\s*name\s*=\s*["\']detail["\']\s*\)'
    )

    replacement = (
        'path("", premium_wishlist, name="detail")'
    )

    urls_text, count = re.subn(
        pattern,
        replacement,
        urls_text,
        count=1
    )

    if count != 1:

        raise SystemExit(
            "Wishlist route differs. "
            "Send wishlist/urls.py for inspection."
        )

    urls_text += "\n"

    urls_text = (
        "from wishlist.premium import premium_wishlist\n"
        + urls_text
    )

if "</head>" not in base_text:

    raise SystemExit(
        "Base template head missing."
    )

css = Path("static/css/premium-wishlist.css")

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

base_text = re.sub(
    r'<link\b[^>]*premium-wishlist\.css[^>]*>',
    "",
    base_text,
    flags=re.I | re.S
)

link = (
    '<link rel="stylesheet" href="'
    "{% static 'css/premium-wishlist.css' %}"
    f'?v={version}">'
)

base_text = base_text.replace(
    "</head>",
    link + "\n</head>",
    1
)

compile(urls_text, str(urls), "exec")

urls.write_text(urls_text)
base.write_text(base_text)

print("Premium wishlist activated.")
print("CSS version:", version)
PY

cat > wishlist/test_premium_wishlist.py <<'PY'
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product
from wishlist.models import WishlistItem


class PremiumWishlistTests(TestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="wishlist-test-user",
            password="TestPassword123!"
        )

        self.other_user = User.objects.create_user(
            username="wishlist-other-user",
            password="TestPassword123!"
        )

        self.category = Category.objects.create(
            name="Wishlist Test Category",
            slug="wishlist-test-category"
        )

        self.product = Product.objects.create(
            name="Wishlist Test Product",
            slug="wishlist-test-product",
            sku="WISHLIST-TEST-001",
            category=self.category,
            price=Decimal("599.00"),
            stock=5,
            is_active=True
        )

    def test_guest_requires_login(self):

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_empty_wishlist(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertContains(
            response,
            "luxe-wishlist-empty"
        )

    def test_saved_product(self):

        WishlistItem.objects.create(
            user=self.user,
            product=self.product
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertContains(
            response,
            self.product.name
        )

        self.assertContains(
            response,
            "Add to Bag"
        )

    def test_other_users_wishlist_is_private(self):

        WishlistItem.objects.create(
            user=self.other_user,
            product=self.product
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertNotContains(
            response,
            self.product.name
        )

    def test_out_of_stock_product(self):

        self.product.stock = 0

        self.product.save(
            update_fields=["stock"]
        )

        WishlistItem.objects.create(
            user=self.user,
            product=self.product
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("wishlist:detail")
        )

        self.assertContains(
            response,
            "Currently unavailable"
        )

        self.assertNotContains(
            response,
            "Add to Bag"
        )
PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py test wishlist.test_premium_wishlist

python manage.py test

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PREMIUM WISHLIST INSTALLED"
echo "========================================"
echo ""
echo "Wishlist URL: /wishlist/"
echo "Backup: $BACKUP"
echo ""
echo "Refresh your existing browser session."
echo "No additional server started."
echo ""

