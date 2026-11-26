#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/premium-bag-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static cart "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p templates/cart
mkdir -p static/css
mkdir -p static/js

cat > templates/cart/detail.html <<'HTML'
{% extends 'base.html' %}
{% load static fashion_images %}

{% block title %}
Shopping Bag | EZY Smart Shop
{% endblock %}

{% block content %}

<div class="ezy-container luxe-bag">

    <header class="luxe-bag-heading">

        <span class="luxe-bag-eyebrow">
            YOUR STYLE SELECTION
        </span>

        <h1>Shopping Bag.</h1>

        <p>
            Beautiful choices, made by you.
        </p>

        <span lang="ar" dir="rtl">
            اختياراتك الأنيقة
        </span>

    </header>

    {% if items %}

    <div class="luxe-bag-layout">

        <section class="luxe-bag-products">

            <div class="luxe-bag-section-heading">

                <h2>
                    Your Items ({{ item_count }})
                </h2>

                <a href="{% url 'products:list' %}">
                    Continue Shopping
                </a>

            </div>

            {% for item in items %}

            {% fashion_image item.product as photo %}

            <article class="luxe-bag-item">

                <a class="luxe-bag-photo"
                   href="{% url 'products:detail' item.product.slug %}">

                    <img src="{{ photo }}"
                         alt="{{ item.product.name }}"
                         loading="lazy">

                </a>

                <div class="luxe-bag-item-info">

                    <span class="luxe-bag-category">
                        {{ item.product.category.name }}
                    </span>

                    <a class="luxe-bag-name"
                       href="{% url 'products:detail' item.product.slug %}">

                        {{ item.product.name }}

                    </a>

                    {% if item.variant %}

                    <div class="luxe-bag-options">

                        {% if item.variant.size %}

                        <span>
                            Size: {{ item.variant.size }}
                        </span>

                        {% endif %}

                        {% if item.variant.color %}

                        <span>
                            Colour: {{ item.variant.color }}
                        </span>

                        {% endif %}

                    </div>

                    {% endif %}

                    <div class="luxe-bag-price">

                        <strong>₹{{ item.price }}</strong>

                        {% if not item.variant and item.product.mrp > item.price %}

                        <del>
                            ₹{{ item.product.mrp }}
                        </del>

                        {% endif %}

                    </div>

                    {% if item.available %}

                    <span class="luxe-bag-stock">
                        In stock
                    </span>

                    {% else %}

                    <span class="luxe-bag-stock unavailable">

                        {% if item.stock > 0 %}
                            Only {{ item.stock }} available
                        {% else %}
                            Currently out of stock
                        {% endif %}

                    </span>

                    {% endif %}

                    <div class="luxe-bag-item-actions">

                        {% if item.stock > 0 %}

                        <form method="post"
                              class="luxe-bag-quantity-form"
                              action="{% url 'cart:update' item.key %}">

                            {% csrf_token %}

                            <div class="luxe-bag-quantity">

                                <button type="button"
                                        data-bag-minus
                                        aria-label="Decrease quantity">

                                    −

                                </button>

                                <input type="number"
                                       name="quantity"
                                       value="{{ item.quantity }}"
                                       min="1"
                                       max="{{ item.stock }}"
                                       aria-label="Product quantity"
                                       required>

                                <button type="button"
                                        data-bag-plus
                                        aria-label="Increase quantity">

                                    +

                                </button>

                            </div>

                            <button type="submit"
                                    class="luxe-bag-update">

                                Update

                            </button>

                        </form>

                        {% endif %}

                        <form method="post"
                              action="{% url 'cart:remove' item.key %}">

                            {% csrf_token %}

                            <button type="submit"
                                    class="luxe-bag-remove">

                                Remove

                            </button>

                        </form>

                    </div>

                    <div class="luxe-bag-item-total">

                        <span>Item total</span>

                        <strong>₹{{ item.total }}</strong>

                    </div>

                </div>

            </article>

            {% endfor %}

        </section>

        <aside class="luxe-bag-sidebar">

            <section class="luxe-bag-summary">

                <h2>Order Summary</h2>

                <div class="luxe-bag-summary-row">

                    <span>Items</span>

                    <strong>{{ item_count }}</strong>

                </div>

                <div class="luxe-bag-summary-row">

                    <span>Subtotal</span>

                    <strong>₹{{ subtotal }}</strong>

                </div>

                {% if savings > 0 %}

                <div class="luxe-bag-summary-row savings">

                    <span>Product savings</span>

                    <strong>₹{{ savings }}</strong>

                </div>

                {% endif %}

                <div class="luxe-bag-summary-row">

                    <span>Delivery</span>

                    <small>At checkout</small>

                </div>

                <div class="luxe-bag-grand-total">

                    <span>Bag Total</span>

                    <strong>₹{{ subtotal }}</strong>

                </div>

                <p class="luxe-bag-summary-note">

                    Delivery charges and eligible promotional
                    discounts will be calculated at checkout.

                </p>

                {% if savings > 0 %}

                <div class="luxe-bag-saving-banner">

                    You are saving ₹{{ savings }}
                    on these products.

                </div>

                {% endif %}

                <a class="luxe-bag-checkout"
                   href="{% url 'orders:checkout' %}">

                    Proceed to Checkout →

                </a>

                <a class="luxe-bag-continue"
                   href="{% url 'products:list' %}">

                    Continue Shopping

                </a>

            </section>

            <section class="luxe-bag-benefits">

                <div>

                    <strong>Payment Options</strong>

                    <span>
                        Available methods shown at checkout.
                    </span>

                </div>

                <div>

                    <strong>Delivery Information</strong>

                    <span>
                        Based on your delivery address.
                    </span>

                </div>

                <div>

                    <strong>Order Management</strong>

                    <span>
                        Track purchases through your account.
                    </span>

                </div>

            </section>

        </aside>

    </div>

    <div class="luxe-bag-sticky">

        <div>

            <small>Bag Total</small>

            <strong>₹{{ subtotal }}</strong>

        </div>

        <a href="{% url 'orders:checkout' %}">

            Checkout →

        </a>

    </div>

    {% else %}

    <section class="luxe-bag-empty">

        <div class="luxe-bag-empty-icon">

            {% include 'components/icon.html' with name='bag' %}

        </div>

        <span class="luxe-bag-eyebrow">
            SOMETHING BEAUTIFUL AWAITS
        </span>

        <h2>Your bag is waiting.</h2>

        <p>

            Discover your favourite styles and
            start building your perfect collection.

        </p>

        <a href="{% url 'products:list' %}"
           class="luxe-bag-checkout">

            Explore Collection →

        </a>

        {% if request.user.is_authenticated %}

        <a class="luxe-bag-continue"
           href="{% url 'wishlist:detail' %}">

            View My Favourites

        </a>

        {% endif %}

    </section>

    {% endif %}

</div>

{% endblock %}
HTML

cat > static/css/premium-bag.css <<'CSS'

.luxe-bag {
    padding-bottom: 40px;
}

.luxe-bag-heading {
    text-align: center;
    padding: 28px 15px;
    margin: 15px 0 22px;
    border-radius: 14px;
    background: linear-gradient(
        120deg,
        #EADDD0,
        #F6EFE8
    );
}

.luxe-bag-eyebrow {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #80654C;
}

.luxe-bag-heading h1 {
    font-family: Georgia, serif;
    font-size: clamp(30px,5vw,48px);
    font-weight: 400;
    letter-spacing: -1px;
    margin: 12px 0;
    color: #171717;
}

.luxe-bag-heading p {
    font-size: 13px;
    color: #65584C;
}

.luxe-bag-heading > span[lang="ar"] {
    font-size: 14px;
    color: #80654C;
}

.luxe-bag-layout {
    display: grid;
    grid-template-columns:
        minmax(0,1.65fr)
        minmax(280px,1fr);
    gap: 25px;
    align-items: start;
}

.luxe-bag-products,
.luxe-bag-sidebar {
    min-width: 0;
}

.luxe-bag-section-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 15px;
}

.luxe-bag-section-heading h2 {
    font-size: 18px;
    margin: 0;
    color: #171717;
}

.luxe-bag-section-heading a {
    color: #80654C;
    font-size: 11px;
    text-decoration: none;
}

.luxe-bag-item {
    display: grid;
    grid-template-columns: 135px minmax(0,1fr);
    gap: 16px;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 12px;
}

.luxe-bag-photo {
    display: block;
    aspect-ratio: 4 / 5;
    align-self: start;
    background: #F3EEE8;
    border-radius: 8px;
    overflow: hidden;
}

.luxe-bag-photo img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.luxe-bag-item-info {
    min-width: 0;
}

.luxe-bag-category {
    font-size: 10px;
    color: #80654C;
}

.luxe-bag-name {
    display: block;
    color: #171717;
    font-size: 14px;
    font-weight: 600;
    line-height: 1.5;
    margin: 5px 0;
    text-decoration: none;
    overflow-wrap: anywhere;
}

.luxe-bag-options {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin: 8px 0;
}

.luxe-bag-options span {
    background: #F3EEE8;
    padding: 4px 7px;
    border-radius: 4px;
    font-size: 10px;
    color: #65584C;
}

.luxe-bag-price {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin: 10px 0;
}

.luxe-bag-price strong {
    font-size: 17px;
    color: #171717;
}

.luxe-bag-price del {
    font-size: 11px;
    color: #746E68;
}

.luxe-bag-stock {
    font-size: 11px;
    color: #387056;
}

.luxe-bag-stock.unavailable {
    color: #A63B32;
}

.luxe-bag-item-actions {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin: 12px 0;
}

.luxe-bag-item-actions form {
    margin: 0;
}

.luxe-bag-quantity-form {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.luxe-bag-quantity {
    display: flex;
    align-items: center;
    border: 1px solid #DED6CE;
    border-radius: 7px;
    overflow: hidden;
}

.luxe-bag-quantity button {
    width: 34px;
    height: 40px;
    border: 0;
    background: #FFFFFF;
    color: #171717;
    font-size: 18px;
    cursor: pointer;
}

.luxe-bag-quantity input {
    width: 38px;
    height: 40px;
    border: 0;
    padding: 0;
    text-align: center;
    background: #FFFFFF;
    color: #171717;
    appearance: textfield;
}

.luxe-bag-quantity input::-webkit-inner-spin-button {
    appearance: none;
}

.luxe-bag-update {
    background: #171717;
    color: #FFFFFF;
    border: 0;
    border-radius: 6px;
    padding: 10px;
    font-size: 11px;
    cursor: pointer;
}

.luxe-bag-remove {
    border: 0;
    background: transparent;
    color: #8D5149;
    padding: 8px 0;
    font-size: 11px;
    cursor: pointer;
    text-decoration: underline;
}

.luxe-bag-item-total {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    border-top: 1px solid #EBE5DF;
    padding-top: 10px;
    font-size: 12px;
}

.luxe-bag-item-total span {
    color: #746E68;
}

.luxe-bag-summary {
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    padding: 20px;
}

.luxe-bag-summary h2 {
    font-size: 20px;
    margin: 0 0 18px;
    color: #171717;
}

.luxe-bag-summary-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    padding: 11px 0;
    font-size: 13px;
    color: #655E57;
}

.luxe-bag-summary-row strong {
    color: #171717;
}

.luxe-bag-summary-row.savings strong {
    color: #387056;
}

.luxe-bag-grand-total {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 18px 0;
    margin-top: 10px;
    border-top: 1px solid #EBE5DF;
    font-weight: 700;
}

.luxe-bag-grand-total strong {
    font-size: 24px;
    color: #171717;
}

.luxe-bag-summary-note {
    font-size: 11px;
    line-height: 1.7;
    color: #746E68;
}

.luxe-bag-saving-banner {
    background: #EDF5EF;
    color: #387056;
    padding: 12px;
    margin: 15px 0;
    border-radius: 7px;
    font-size: 12px;
    text-align: center;
}

.luxe-bag-checkout {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 48px;
    box-sizing: border-box;
    padding: 12px 18px;
    background: #171717;
    color: #FFFFFF;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    text-decoration: none;
    margin-top: 16px;
}

.luxe-bag-continue {
    display: block;
    text-align: center;
    margin-top: 16px;
    font-size: 12px;
    color: #80654C;
    text-decoration: none;
}

.luxe-bag-benefits {
    background: #F4EEE8;
    border-radius: 12px;
    padding: 18px;
    margin-top: 15px;
}

.luxe-bag-benefits div + div {
    border-top: 1px solid #E3D9CF;
    padding-top: 14px;
    margin-top: 14px;
}

.luxe-bag-benefits strong {
    display: block;
    font-size: 12px;
    color: #171717;
    margin-bottom: 5px;
}

.luxe-bag-benefits span {
    display: block;
    color: #655E57;
    font-size: 11px;
    line-height: 1.5;
}

.luxe-bag-empty {
    text-align: center;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 14px;
    padding: 45px 20px;
}

.luxe-bag-empty-icon {
    display: grid;
    place-items: center;
    width: 95px;
    height: 95px;
    background: #F0E5DA;
    color: #80654C;
    border-radius: 50%;
    margin: 0 auto 25px;
}

.luxe-bag-empty-icon svg {
    width: 40px;
    height: 40px;
}

.luxe-bag-empty h2 {
    font-family: Georgia, serif;
    font-size: 28px;
    font-weight: 400;
    color: #171717;
}

.luxe-bag-empty p {
    max-width: 350px;
    margin: 15px auto;
    font-size: 13px;
    color: #746E68;
    line-height: 1.7;
}

.luxe-bag-empty .luxe-bag-checkout {
    max-width: 260px;
    margin: 22px auto 0;
}

.luxe-bag-sticky {
    display: none;
}

@media(max-width:767px) {

    .luxe-bag {
        padding-bottom: 100px;
    }

    .luxe-bag-heading {
        padding: 22px 12px;
    }

    .luxe-bag-layout {
        grid-template-columns: minmax(0,1fr);
        gap: 15px;
    }

    .luxe-bag-item {
        grid-template-columns:
            100px minmax(0,1fr);
        padding: 10px;
        gap: 12px;
    }

    .luxe-bag-name {
        font-size: 12px;
    }

    .luxe-bag-price strong {
        font-size: 15px;
    }

    .luxe-bag-summary {
        padding: 16px;
    }

    .luxe-bag-sticky {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 15px;
        position: fixed;
        left: 0;
        right: 0;
        bottom: calc(
            72px + env(safe-area-inset-bottom)
        );
        padding: 12px 15px;
        background: #FFFFFF;
        border-top: 1px solid #EBE5DF;
        z-index: 90;
    }

    .luxe-bag-sticky small {
        display: block;
        color: #746E68;
        font-size: 10px;
        margin-bottom: 5px;
    }

    .luxe-bag-sticky strong {
        display: block;
        font-size: 19px;
        color: #171717;
    }

    .luxe-bag-sticky a {
        flex: 1;
        max-width: 220px;
        text-align: center;
        padding: 15px 12px;
        border-radius: 8px;
        background: #171717;
        color: #FFFFFF;
        text-decoration: none;
        font-size: 13px;
        font-weight: 700;
    }
}

CSS

cat > static/js/premium-bag.js <<'JS'

document.addEventListener("DOMContentLoaded", () => {

    document.querySelectorAll(
        ".luxe-bag-quantity-form"
    ).forEach(form => {

        const input = form.querySelector(
            'input[name="quantity"]'
        );

        if (!input) return;

        function changeQuantity(amount) {

            const minimum = Number(input.min) || 1;

            const maximum = Number(input.max) || 1;

            const current = Math.floor(
                Number(input.value) || 1
            );

            input.value = Math.min(
                maximum,
                Math.max(
                    minimum,
                    current + amount
                )
            );

        }

        form.querySelector(
            "[data-bag-minus]"
        )?.addEventListener("click", () => {

            changeQuantity(-1);

        });

        form.querySelector(
            "[data-bag-plus]"
        )?.addEventListener("click", () => {

            changeQuantity(1);

        });

    });

});

JS

python - <<'PY'
from pathlib import Path
import hashlib
import re

base = Path("templates/base.html")

text = base.read_text()

if "</head>" not in text or "</body>" not in text:

    raise SystemExit(
        "Base template structure differs."
    )

css = Path("static/css/premium-bag.css")
js = Path("static/js/premium-bag.js")

cv = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

jv = hashlib.sha256(
    js.read_bytes()
).hexdigest()[:12]

text = re.sub(
    r'<link\b[^>]*premium-bag\.css[^>]*>',
    "",
    text,
    flags=re.I | re.S
)

text = re.sub(
    r'<script\b[^>]*premium-bag\.js[^>]*>'
    r'\s*</script>',
    "",
    text,
    flags=re.I | re.S
)

text = text.replace(
    "</head>",
    '<link rel="stylesheet" href="'
    "{% static 'css/premium-bag.css' %}"
    f'?v={cv}">\n</head>',
    1
)

text = text.replace(
    "</body>",
    '<script defer src="'
    "{% static 'js/premium-bag.js' %}"
    f'?v={jv}"></script>\n</body>',
    1
)

base.write_text(text)

print("Premium shopping bag activated.")
print("CSS version:", cv)
print("JavaScript version:", jv)

PY

cat > cart/test_premium_bag.py <<'PY'
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product


class PremiumBagTests(TestCase):

    def setUp(self):

        category = Category.objects.create(
            name="Premium Bag Test",
            slug="premium-bag-test"
        )

        self.product = Product.objects.create(
            category=category,
            name="Test Fashion Product",
            slug="test-fashion-bag-product",
            sku="BAG-TEST-001",
            price=Decimal("599.00"),
            mrp=Decimal("799.00"),
            stock=5,
            is_active=True
        )

    def add_product(self):

        return self.client.post(
            reverse(
                "cart:add",
                args=[self.product.pk]
            ),
            {"quantity": 1}
        )

    def test_empty_bag(self):

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            "Your bag is waiting."
        )

    def test_product_added(self):

        self.add_product()

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            self.product.name
        )

        self.assertContains(
            response,
            "Proceed to Checkout"
        )

        self.assertEqual(
            response.context["subtotal"],
            Decimal("599.00")
        )

    def test_quantity_update(self):

        self.add_product()

        key = f"{self.product.pk}:0"

        self.client.post(
            reverse(
                "cart:update",
                args=[key]
            ),
            {"quantity": 3}
        )

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.context["subtotal"],
            Decimal("1797.00")
        )

    def test_stock_limit(self):

        self.add_product()

        key = f"{self.product.pk}:0"

        self.client.post(
            reverse(
                "cart:update",
                args=[key]
            ),
            {"quantity": 100}
        )

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.context["subtotal"],
            Decimal("599.00")
        )

    def test_remove_product(self):

        self.add_product()

        key = f"{self.product.pk}:0"

        self.client.post(
            reverse(
                "cart:remove",
                args=[key]
            )
        )

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            "Your bag is waiting."
        )

    def test_savings_calculation(self):

        self.add_product()

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.context["savings"],
            Decimal("200.00")
        )

    def test_cart_session_isolation(self):

        from django.test import Client

        self.add_product()

        other_client = Client()

        response = other_client.get(
            reverse("cart:detail")
        )

        self.assertContains(
            response,
            "Your bag is waiting."
        )

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py test cart.test_premium_bag

python manage.py test

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PREMIUM SHOPPING BAG INSTALLED"
echo "========================================"
echo ""
echo "Shopping Bag: /cart/"
echo "Backup: $BACKUP"
echo ""
echo "Refresh your existing browser session."
echo "No additional server started."
echo ""

