#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/luxury-detail-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static products cart "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p templates/products
mkdir -p static/css
mkdir -p static/js

cat > templates/products/luxury_detail.html <<'HTML'
{% extends 'base.html' %}
{% load static seo_tags discovery_tags review_tags %}
{% load fashion_images l10n %}

{% block title %}
{{ product.name }} | EZY Smart Shop
{% endblock %}

{% block content %}

{% product_jsonld product %}
{% fashion_image product as main_photo %}

<div class="ezy-container luxe-detail">

    <nav class="luxe-breadcrumb"
         aria-label="Breadcrumb">

        <a href="{% url 'home' %}">Home</a>

        <span>›</span>

        <a href="{% url 'products:list' %}">
            Shop
        </a>

        <span>›</span>

        <a href="{% url 'products:list' %}?category={{ product.category.slug|urlencode }}">
            {{ product.category.name }}
        </a>

    </nav>

    <div class="luxe-detail-layout">

        <section class="luxe-gallery">

            <div class="luxe-gallery-track">

                <button type="button"
                        class="luxe-gallery-photo"
                        data-preview="{{ main_photo }}">

                    <img src="{{ main_photo }}"
                         alt="{{ product.name }}"
                         fetchpriority="high">

                </button>

            </div>

            <span class="luxe-gallery-hint">
                Tap photograph to enlarge
            </span>

        </section>

        <section class="luxe-product-info">

            <span class="luxe-eyebrow">

                {% if product.brand %}
                    {{ product.brand.name }}
                {% else %}
                    THE EZY STYLE EDIT
                {% endif %}

            </span>

            <h1>{{ product.name }}</h1>

            <div class="luxe-price-row">

                <strong id="luxe-price">

                    {% if has_variants %}
                        Select an option
                    {% else %}
                        ₹{{ product.price }}
                    {% endif %}

                </strong>

                {% if not has_variants %}

                    {% if product.mrp > product.price %}

                    <del>₹{{ product.mrp }}</del>

                    <span class="luxe-discount">
                        {{ product.discount_percentage }}% OFF
                    </span>

                    {% endif %}

                {% endif %}

            </div>

            <p class="luxe-description">
                {{ product.short_description }}
            </p>

            <div class="luxe-stock-status"
                 id="luxe-stock"
                 aria-live="polite">

                {% if has_variants %}

                    Select your preferred option

                {% elif product.stock > 0 %}

                    In stock

                {% else %}

                    Currently unavailable

                {% endif %}

            </div>

            {% if can_purchase %}

            <form method="post"
                  action="{% url 'cart:add' product.pk %}"
                  id="luxe-purchase-form">

                {% csrf_token %}

                {% if has_variants %}

                <fieldset class="luxe-variants">

                    <legend>
                        Select Size / Colour
                    </legend>

                    <div class="luxe-variant-grid">

                        {% for variant in variants %}

                        <label class="luxe-variant">

                            <input type="radio"
                                   name="variant"
                                   value="{{ variant.pk }}"
                                   data-price="{{ variant.price|unlocalize }}"
                                   data-stock="{{ variant.stock }}"
                                   required
                                   {% if not variant.stock %}disabled{% endif %}>

                            <span>

                                {% if variant.size %}
                                    {{ variant.size }}
                                {% endif %}

                                {% if variant.color %}
                                    {{ variant.color }}
                                {% endif %}

                                {% if not variant.size and not variant.color %}
                                    {{ variant.sku }}
                                {% endif %}

                                {% if not variant.stock %}
                                    <small>Sold out</small>
                                {% endif %}

                            </span>

                        </label>

                        {% endfor %}

                    </div>

                </fieldset>

                {% endif %}

                <div class="luxe-quantity-row">

                    <strong>Quantity</strong>

                    <div class="luxe-quantity">

                        <button type="button"
                                data-quantity-minus
                                aria-label="Decrease quantity">
                            −
                        </button>

                        <input type="number"
                               name="quantity"
                               id="luxe-quantity"
                               value="1"
                               min="1"
                               max="{% if has_variants %}1{% else %}{{ product.stock }}{% endif %}"
                               required>

                        <button type="button"
                                data-quantity-plus
                                aria-label="Increase quantity">
                            +
                        </button>

                    </div>

                </div>

                <div class="luxe-purchase-total">

                    <span>Item total</span>

                    <strong id="luxe-total"
                            data-base-price="{{ product.price|unlocalize }}">

                        {% if has_variants %}
                            —
                        {% else %}
                            ₹{{ product.price }}
                        {% endif %}

                    </strong>

                </div>

                <div class="luxe-purchase-actions">

                    <button type="submit"
                            class="luxe-add-button">

                        Add to Bag

                    </button>

                    <button type="submit"
                            name="buy_now"
                            value="1"
                            class="luxe-buy-button">

                        Buy Now

                    </button>

                </div>

            </form>

            {% else %}

            <div class="luxe-unavailable">
                This product is currently unavailable.
            </div>

            {% endif %}

            {% if request.user.is_authenticated %}

            <form method="post"
                  action="{% url 'wishlist:add' product.pk %}">

                {% csrf_token %}

                <button type="submit"
                        class="luxe-wishlist">

                    {% include 'components/icon.html' with name='heart' %}

                    Save to Wishlist

                </button>

            </form>

            {% else %}

            <a class="luxe-wishlist"
               href="{% url 'accounts:login' %}?next={{ request.path|urlencode }}">

                Save to Wishlist

            </a>

            {% endif %}

            <div class="luxe-benefits">

                <div>
                    <strong>Delivery</strong>
                    <small>Calculated at checkout</small>
                </div>

                <div>
                    <strong>Payment</strong>
                    <small>Available options at checkout</small>
                </div>

                <div>
                    <strong>Order support</strong>
                    <small>Manage purchases in your account</small>
                </div>

            </div>

            <div class="luxe-information">

                <details open>

                    <summary>
                        Product Details
                    </summary>

                    <div>
                        {{ product.description|linebreaks }}
                    </div>

                </details>

                <details>

                    <summary>
                        Product Information
                    </summary>

                    <div>

                        <p>SKU: {{ product.sku }}</p>

                        <p>
                            Category:
                            {{ product.category.name }}
                        </p>

                        {% if product.brand %}
                        <p>
                            Brand:
                            {{ product.brand.name }}
                        </p>
                        {% endif %}

                    </div>

                </details>

                <details>

                    <summary>
                        Delivery & Returns
                    </summary>

                    <div>

                        <p>
                            Delivery availability and charges
                            depend on your address.
                        </p>

                        <p>
                            Eligible return requests can be
                            submitted through your account.
                        </p>

                    </div>

                </details>

            </div>

            <a class="luxe-image-credit"
               href="{% url 'image_credits' %}">

                Photograph credits

            </a>

        </section>

    </div>

    {% if related_products %}

    <section class="ezy-section">

        <div class="ezy-section-heading">

            <h2>You May Also Like</h2>

            <a href="{% url 'products:list' %}">
                Explore
            </a>

        </div>

        <div class="ezy-grid">

            {% for product in related_products %}

                {% include 'components/premium_product.html' %}

            {% endfor %}

        </div>

    </section>

    {% endif %}

    {% product_reviews product %}

    {% discovery_recommendations product %}

</div>

<dialog id="luxe-image-dialog"
        class="luxe-image-dialog"
        aria-label="Product photograph">

    <button type="button"
            data-close-preview
            aria-label="Close photograph">
        ✕
    </button>

    <img id="luxe-preview-image"
         alt="{{ product.name }}">

</dialog>

{% if can_purchase %}

<div class="luxe-sticky-purchase">

    <a href="{% url 'cart:detail' %}"
       aria-label="View shopping bag">

        {% include 'components/icon.html' with name='bag' %}

    </a>

    <button type="button"
            data-scroll-purchase>

        {% if has_variants %}
            Choose Options
        {% else %}
            Add to Bag
        {% endif %}

    </button>

</div>

{% endif %}

{% endblock %}
HTML

cat > static/css/luxury-detail.css <<'CSS'

.luxe-detail {
    max-width: 1200px;
    padding-bottom: 25px;
}

.luxe-breadcrumb {
    display: flex;
    align-items: center;
    gap: 9px;
    flex-wrap: wrap;
    padding: 15px 0;
    font-size: 11px;
    color: #746E68;
}

.luxe-breadcrumb a {
    color: inherit;
    text-decoration: none;
}

.luxe-detail-layout {
    display: grid;
    grid-template-columns:
        minmax(0,1.05fr)
        minmax(0,1fr);
    gap: 40px;
}

.luxe-gallery {
    min-width: 0;
}

.luxe-gallery-track {
    display: flex;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    scrollbar-width: none;
    border-radius: 14px;
    background: #F2ECE5;
}

.luxe-gallery-photo {
    flex: 0 0 100%;
    padding: 0;
    border: 0;
    background: transparent;
    aspect-ratio: 4 / 5;
    scroll-snap-align: start;
    cursor: zoom-in;
}

.luxe-gallery-photo img {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: contain;
}

.luxe-gallery-hint {
    display: block;
    text-align: center;
    color: #746E68;
    font-size: 10px;
    padding: 10px;
}

.luxe-product-info {
    min-width: 0;
    padding: 10px 0;
}

.luxe-eyebrow {
    color: #80654C;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
}

.luxe-product-info h1 {
    font-family: Georgia, serif;
    font-size: clamp(25px,4vw,38px);
    line-height: 1.2;
    font-weight: 400;
    color: #171717;
    margin: 12px 0;
}

.luxe-price-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    margin: 16px 0;
}

.luxe-price-row strong {
    font-size: 25px;
    color: #171717;
}

.luxe-price-row del {
    font-size: 14px;
    color: #817A73;
}

.luxe-discount {
    padding: 5px 8px;
    border-radius: 5px;
    background: #171717;
    color: white;
    font-size: 10px;
}

.luxe-description {
    color: #655E57;
    font-size: 14px;
    line-height: 1.7;
}

.luxe-stock-status {
    color: #387056;
    font-size: 12px;
    margin: 16px 0;
}

.luxe-variants {
    border: 0;
    margin: 20px 0;
    padding: 0;
    min-width: 0;
}

.luxe-variants legend {
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 12px;
}

.luxe-variant-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
}

.luxe-variant {
    position: relative;
    cursor: pointer;
}

.luxe-variant input {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
}

.luxe-variant span {
    display: grid;
    place-items: center;
    min-width: 48px;
    min-height: 44px;
    padding: 8px 13px;
    border: 1px solid #DED6CE;
    border-radius: 8px;
    background: white;
    font-size: 12px;
    box-sizing: border-box;
}

.luxe-variant input:checked + span {
    background: #171717;
    color: white;
    border-color: #171717;
}

.luxe-variant input:focus-visible + span {
    outline: 2px solid #80654C;
    outline-offset: 3px;
}

.luxe-variant input:disabled + span {
    opacity: .4;
    text-decoration: line-through;
    cursor: not-allowed;
}

.luxe-variant small {
    font-size: 9px;
}

.luxe-quantity-row,
.luxe-purchase-total {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 16px 0;
    border-top: 1px solid #EBE5DF;
    font-size: 13px;
}

.luxe-quantity {
    display: flex;
    align-items: center;
    border: 1px solid #DED6CE;
    border-radius: 8px;
    overflow: hidden;
    background: white;
}

.luxe-quantity button {
    width: 40px;
    height: 40px;
    border: 0;
    background: white;
    color: #171717;
    font-size: 20px;
}

.luxe-quantity input {
    width: 45px;
    height: 40px;
    text-align: center;
    border: 0;
    background: white;
    color: #171717;
    font-size: 14px;
    appearance: textfield;
}

.luxe-quantity input::-webkit-inner-spin-button {
    appearance: none;
}

.luxe-purchase-total strong {
    font-size: 18px;
}

.luxe-purchase-actions {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
}

.luxe-add-button,
.luxe-buy-button {
    min-height: 50px;
    padding: 12px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
}

.luxe-add-button {
    background: #171717;
    color: white;
    border: 1px solid #171717;
}

.luxe-buy-button {
    background: #E8D7C5;
    color: #171717;
    border: 1px solid #E8D7C5;
}

.luxe-wishlist {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 100%;
    padding: 13px;
    margin-top: 10px;
    box-sizing: border-box;
    background: white;
    color: #171717;
    border: 1px solid #DED6CE;
    border-radius: 8px;
    text-decoration: none;
    font-size: 12px;
}

.luxe-wishlist svg {
    width: 18px;
    height: 18px;
}

.luxe-benefits {
    display: grid;
    grid-template-columns: repeat(3,minmax(0,1fr));
    gap: 8px;
    margin: 24px 0;
}

.luxe-benefits div {
    background: #F4EEE8;
    padding: 13px 8px;
    border-radius: 8px;
    text-align: center;
}

.luxe-benefits strong {
    display: block;
    font-size: 11px;
    margin-bottom: 6px;
}

.luxe-benefits small {
    display: block;
    color: #655E57;
    font-size: 10px;
    line-height: 1.5;
}

.luxe-information details {
    border-bottom: 1px solid #EBE5DF;
    padding: 16px 0;
}

.luxe-information summary {
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
}

.luxe-information details div {
    color: #655E57;
    font-size: 13px;
    line-height: 1.7;
}

.luxe-image-credit {
    display: inline-block;
    color: #74604A;
    font-size: 11px;
    margin-top: 15px;
}

.luxe-image-dialog {
    width: 100%;
    height: 100%;
    max-width: 100%;
    max-height: 100%;
    padding: 0;
    border: 0;
    background: #171717;
}

.luxe-image-dialog[open] {
    display: grid;
    place-items: center;
}

.luxe-image-dialog img {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.luxe-image-dialog button {
    position: absolute;
    top: 18px;
    right: 18px;
    z-index: 2;
    border: 0;
    border-radius: 50%;
    width: 44px;
    height: 44px;
    background: white;
    color: #171717;
}

.luxe-sticky-purchase {
    display: none;
}

.luxe-unavailable {
    padding: 15px;
    background: #F4EEE8;
    border-radius: 8px;
    font-size: 13px;
}

@media(max-width:767px) {

    .luxe-detail-layout {
        grid-template-columns: minmax(0,1fr);
        gap: 12px;
    }

    .luxe-detail {
        padding-bottom: 95px;
    }

    .luxe-product-info h1 {
        font-size: 26px;
    }

    .luxe-price-row strong {
        font-size: 22px;
    }

    .luxe-gallery-photo {
        aspect-ratio: 4 / 5;
    }

    .luxe-sticky-purchase {
        position: fixed;
        left: 0;
        right: 0;
        bottom: calc(
            72px + env(safe-area-inset-bottom)
        );
        display: flex;
        gap: 10px;
        padding: 10px 14px;
        background: white;
        border-top: 1px solid #EBE5DF;
        z-index: 90;
    }

    .luxe-sticky-purchase a {
        display: grid;
        place-items: center;
        width: 48px;
        height: 46px;
        color: #171717;
        border: 1px solid #DED6CE;
        border-radius: 8px;
    }

    .luxe-sticky-purchase svg {
        width: 22px;
        height: 22px;
    }

    .luxe-sticky-purchase button {
        flex: 1;
        border: 0;
        border-radius: 8px;
        background: #171717;
        color: white;
        font-size: 14px;
        font-weight: 700;
    }
}

CSS

cat > static/js/luxury-detail.js <<'JS'

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById(
        "luxe-purchase-form"
    );

    const dialog = document.getElementById(
        "luxe-image-dialog"
    );

    const preview = document.getElementById(
        "luxe-preview-image"
    );

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    document.querySelectorAll(
        "[data-preview]"
    ).forEach(button => {

        button.addEventListener("click", () => {

            if (!dialog || !preview) return;

            const url = new URL(
                button.dataset.preview,
                window.location.href
            );

            if (url.origin !== window.location.origin) {
                return;
            }

            preview.src = url.href;

            dialog.showModal();

        });

    });

    document.querySelector(
        "[data-close-preview]"
    )?.addEventListener("click", () => {

        dialog?.close();

    });

    if (!form) return;

    const quantity = document.getElementById(
        "luxe-quantity"
    );

    const price = document.getElementById(
        "luxe-price"
    );

    const total = document.getElementById(
        "luxe-total"
    );

    const stock = document.getElementById(
        "luxe-stock"
    );

    const variants = Array.from(
        form.querySelectorAll(
            'input[name="variant"]'
        )
    );

    const formatter = new Intl.NumberFormat(
        "en-IN",
        {
            style: "currency",
            currency: "INR"
        }
    );

    let currentPrice = Number(
        total.dataset.basePrice
    );

    function normalizeQuantity() {

        const max = Math.max(
            1,
            Number(quantity.max) || 1
        );

        quantity.value = Math.min(
            max,
            Math.max(
                1,
                Math.floor(
                    Number(quantity.value) || 1
                )
            )
        );

    }

    function updateTotal() {

        normalizeQuantity();

        if (
            variants.length &&
            !form.querySelector(
                'input[name="variant"]:checked'
            )
        ) {

            total.textContent = "—";
            return;

        }

        total.textContent = formatter.format(
            currentPrice * Number(quantity.value)
        );

    }

    variants.forEach(variant => {

        variant.addEventListener("change", () => {

            if (!variant.checked) return;

            currentPrice = Number(
                variant.dataset.price
            );

            quantity.max = Number(
                variant.dataset.stock
            );

            price.textContent = formatter.format(
                currentPrice
            );

            stock.textContent =
                Number(variant.dataset.stock) > 0
                ? "In stock"
                : "Currently unavailable";

            updateTotal();

        });

    });

    document.querySelector(
        "[data-quantity-minus]"
    )?.addEventListener("click", () => {

        quantity.value =
            Number(quantity.value) - 1;

        updateTotal();

    });

    document.querySelector(
        "[data-quantity-plus]"
    )?.addEventListener("click", () => {

        quantity.value =
            Number(quantity.value) + 1;

        updateTotal();

    });

    quantity.addEventListener(
        "change",
        updateTotal
    );

    quantity.addEventListener(
        "input",
        updateTotal
    );

    document.querySelector(
        "[data-scroll-purchase]"
    )?.addEventListener("click", () => {

        form.scrollIntoView({

            behavior:
                reducedMotion ? "auto" : "smooth",

            block: "center"

        });

        const selected = form.querySelector(
            'input[name="variant"]:checked'
        );

        if (variants.length && !selected) {

            variants.find(
                item => !item.disabled
            )?.focus({
                preventScroll: true
            });

        } else {

            form.querySelector(
                ".luxe-add-button"
            )?.focus({
                preventScroll: true
            });

        }

    });

    updateTotal();

});

JS

python - <<'PY'
from pathlib import Path
import re
import hashlib
import ast

views = Path("products/views.py")
text = views.read_text()

tree = ast.parse(text)

detail = next(
    (
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "product_detail"
    ),
    None
)

if detail is None:
    raise SystemExit("Product detail view not found.")

if "'has_variants':" not in text and '"has_variants":' not in text:

    pattern = (
        r"(['\"]variants['\"]\s*:\s*variants\s*,?)"
    )

    def add_context(match):

        original = match.group(1).rstrip(",")

        return original + """,
        'has_variants': product.variants.exists(),
        'can_purchase': (
            product.variants.filter(
                is_active=True,
                stock__gt=0
            ).exists()
            if product.variants.exists()
            else product.stock > 0
        ),
"""

    text, count = re.subn(
        pattern,
        add_context,
        text,
        count=1
    )

    if count != 1:

        raise SystemExit(
            "Product context differs. "
            "Send products/views.py."
        )

if "can_purchase" not in text:
    raise SystemExit("Purchase availability context missing.")

compile(text, str(views), "exec")

cart = Path("cart/views.py")
cart_text = cart.read_text()

tree = ast.parse(cart_text)

add_view = next(
    (
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "add"
    ),
    None
)

if add_view is None:

    raise SystemExit(
        "Cart add view not found. "
        "Send cart/views.py."
    )

lines = cart_text.splitlines(keepends=True)

if 'request.POST.get("buy_now")' not in ast.get_source_segment(
    cart_text, add_view
):

    last = add_view.body[-1]

    if not isinstance(last, ast.Return):

        raise SystemExit(
            "Cart success redirect differs."
        )

    call = last.value

    if not (
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == "redirect"
        and call.args
        and isinstance(call.args[0], ast.Constant)
        and call.args[0].value == "cart:detail"
    ):

        raise SystemExit(
            "Cart redirect could not be verified."
        )

    indent = " " * last.col_offset

    lines.insert(
        last.lineno - 1,
        indent
        + 'if request.POST.get("buy_now") == "1":\n'
        + indent
        + '    return redirect("orders:checkout")\n\n'
    )

    cart_text = "".join(lines)

compile(cart_text, str(cart), "exec")

base = Path("templates/base.html")
base_text = base.read_text()

if "</head>" not in base_text or "</body>" not in base_text:
    raise SystemExit("Base template structure differs.")

css = Path("static/css/luxury-detail.css")
js = Path("static/js/luxury-detail.js")

cv = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

jv = hashlib.sha256(
    js.read_bytes()
).hexdigest()[:12]

base_text = re.sub(
    r'<link\b[^>]*luxury-detail\.css[^>]*>',
    "",
    base_text,
    flags=re.I | re.S
)

base_text = re.sub(
    r'<script\b[^>]*luxury-detail\.js[^>]*>'
    r'\s*</script>',
    "",
    base_text,
    flags=re.I | re.S
)

base_text = base_text.replace(
    "</head>",
    '<link rel="stylesheet" href="'
    "{% static 'css/luxury-detail.css' %}"
    f'?v={cv}">\n</head>',
    1
)

base_text = base_text.replace(
    "</body>",
    '<script defer src="'
    "{% static 'js/luxury-detail.js' %}"
    f'?v={jv}"></script>\n</body>',
    1
)

views.write_text(text)
cart.write_text(cart_text)
base.write_text(base_text)

Path("templates/products/detail.html").write_text(
    Path(
        "templates/products/luxury_detail.html"
    ).read_text()
)

print("Luxury product detail activated.")
print("Buy Now checkout redirect connected.")
print("CSS version:", cv)
print("JavaScript version:", jv)

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py shell <<'PY'
from django.test import Client
from django.urls import reverse
from products.models import Product

client = Client(HTTP_HOST="localhost")

products = Product.objects.filter(
    is_active=True,
    category__is_active=True
)[:10]

for product in products:

    response = client.get(
        reverse(
            "products:detail",
            args=[product.slug]
        )
    )

    assert response.status_code == 200

    assert b"luxe-detail-layout" in response.content

    assert b"luxury-detail.css?v=" in response.content

    print("PASS:", product.name)

print("Product detail verification completed.")

for url in ["/", "/shop/", "/search/", "/cart/"]:

    response = client.get(url)

    assert response.status_code == 200, url

    print("PASS:", url)

PY

python manage.py test

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " LUXURY PRODUCT DETAIL INSTALLED"
echo "========================================"
echo ""
echo "Backup: $BACKUP"
echo "Refresh your existing browser session."
echo "No additional server started."
echo ""

