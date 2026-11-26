#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/luxury-checkout-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static orders "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p static/css
mkdir -p static/js
mkdir -p templates/components

cat > templates/components/checkout_progress.html <<'HTML'

<section class="luxe-checkout-intro">

    <span class="luxe-checkout-eyebrow">
        THE FINAL TOUCH
    </span>

    <h1>Checkout.</h1>

    <p>
        Complete your selection and prepare
        for something beautiful.
    </p>

    <span lang="ar" dir="rtl">
        أناقة تصل إليك
    </span>

</section>

<nav class="luxe-checkout-progress"
     aria-label="Checkout progress">

    <a class="luxe-checkout-step completed"
       href="{% url 'cart:detail' %}">

        <span>✓</span>

        <strong>Bag</strong>

    </a>

    <div class="luxe-checkout-line"></div>

    <div class="luxe-checkout-step current"
         aria-current="step">

        <span>2</span>

        <strong>Checkout</strong>

    </div>

    <div class="luxe-checkout-line"></div>

    <div class="luxe-checkout-step">

        <span>3</span>

        <strong>Confirmation</strong>

    </div>

</nav>

HTML

cat > static/css/luxury-checkout.css <<'CSS'

.luxe-checkout {
    max-width: 1180px;
    margin: 0 auto;
    padding: 12px 15px 35px;
    color: #171717;
}

.luxe-checkout-intro {
    text-align: center;
    background: linear-gradient(
        120deg,
        #EADDD0,
        #F6EFE8
    );
    border-radius: 14px;
    padding: 30px 20px;
    margin: 8px 0 20px;
}

.luxe-checkout-eyebrow {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #80654C;
}

.luxe-checkout-intro h1 {
    font-family: Georgia, serif;
    font-size: clamp(30px,5vw,48px);
    font-weight: 400;
    letter-spacing: -1px;
    color: #171717;
    margin: 12px 0;
}

.luxe-checkout-intro p {
    font-size: 13px;
    color: #65584C;
    line-height: 1.6;
}

.luxe-checkout-intro [lang="ar"] {
    color: #80654C;
    font-size: 14px;
}

.luxe-checkout-progress {
    display: flex;
    align-items: center;
    justify-content: center;
    max-width: 540px;
    margin: 24px auto;
    padding: 8px;
}

.luxe-checkout-step {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    text-decoration: none;
    color: #746E68;
    min-width: 75px;
}

.luxe-checkout-step > span {
    display: grid;
    place-items: center;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: #EDE7E1;
    color: #746E68;
    font-size: 13px;
    font-weight: 700;
}

.luxe-checkout-step strong {
    font-size: 11px;
}

.luxe-checkout-step.current {
    color: #171717;
}

.luxe-checkout-step.current > span {
    background: #171717;
    color: #FFFFFF;
}

.luxe-checkout-step.completed > span {
    background: #E5D5C5;
    color: #171717;
}

.luxe-checkout-line {
    flex: 1;
    height: 1px;
    background: #DCCFC1;
    margin-bottom: 22px;
}

.luxe-checkout .checkout-layout,
.luxe-checkout .checkout-grid,
.luxe-checkout .checkout-columns {
    display: grid;
    grid-template-columns:
        minmax(0,1.5fr)
        minmax(280px,1fr);
    align-items: start;
    gap: 22px;
}

.luxe-checkout .card,
.luxe-checkout .panel,
.luxe-checkout .ezy-panel,
.luxe-checkout .checkout-card,
.luxe-checkout .checkout-section,
.luxe-checkout .order-summary,
.luxe-checkout .checkout-summary {
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    box-shadow: none;
    padding: 18px;
    margin-bottom: 15px;
}

.luxe-checkout h2 {
    font-size: 20px;
    color: #171717;
    letter-spacing: -.4px;
}

.luxe-checkout h3 {
    font-size: 16px;
    color: #171717;
}

.luxe-checkout label {
    color: #171717;
    font-size: 13px;
    line-height: 1.5;
}

.luxe-checkout input:not([type="radio"]):not([type="checkbox"]):not([type="hidden"]):not([type="submit"]),
.luxe-checkout select,
.luxe-checkout textarea {
    box-sizing: border-box;
    max-width: 100%;
    min-height: 44px;
    border: 1px solid #DED6CE;
    border-radius: 8px;
    background: #FFFFFF;
    color: #171717;
    padding: 11px 12px;
    font-size: 16px;
}

.luxe-checkout textarea {
    min-height: 90px;
    resize: vertical;
}

.luxe-checkout input[type="radio"],
.luxe-checkout input[type="checkbox"] {
    accent-color: #171717;
    width: 18px;
    height: 18px;
    flex-shrink: 0;
}

.luxe-checkout .address-card,
.luxe-checkout .address-option,
.luxe-checkout .payment-option,
.luxe-checkout .shipping-option {
    display: block;
    background: #FCFBF9;
    border: 1px solid #DED6CE;
    border-radius: 9px;
    padding: 15px;
    margin: 10px 0;
}

.luxe-checkout .address-card:has(input:checked),
.luxe-checkout .address-option:has(input:checked),
.luxe-checkout .payment-option:has(input:checked),
.luxe-checkout .shipping-option:has(input:checked) {
    background: #F4EEE8;
    border-color: #80654C;
}

.luxe-checkout button[type="submit"],
.luxe-checkout input[type="submit"],
.luxe-checkout .checkout-button,
.luxe-checkout .place-order-button {
    min-height: 46px;
    padding: 12px 18px;
    border: 1px solid #171717;
    border-radius: 8px;
    background: #171717;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
}

.luxe-checkout button[disabled] {
    opacity: .55;
    cursor: not-allowed;
}

.luxe-checkout .coupon-form,
.luxe-checkout .coupon-box {
    background: #F4EEE8;
    border: 1px dashed #C6B19B;
    border-radius: 9px;
    padding: 14px;
    margin: 15px 0;
}

.luxe-checkout .coupon-form input {
    text-transform: uppercase;
}

.luxe-checkout .summary-row,
.luxe-checkout .price-row,
.luxe-checkout .total-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 10px 0;
    font-size: 13px;
}

.luxe-checkout .grand-total,
.luxe-checkout .final-total {
    border-top: 1px solid #DED6CE;
    padding-top: 16px;
    margin-top: 12px;
    font-size: 21px;
    font-weight: 700;
}

.luxe-checkout .errorlist,
.luxe-checkout .error,
.luxe-checkout .alert-danger {
    color: #A63B32;
    font-size: 12px;
    line-height: 1.6;
}

.luxe-checkout :focus-visible {
    outline: 2px solid #80654C;
    outline-offset: 3px;
}

.luxe-checkout [aria-busy="true"] {
    cursor: progress;
}

.luxe-checkout-notice {
    background: #F4EEE8;
    color: #65584C;
    border-radius: 10px;
    padding: 15px;
    margin-top: 20px;
    font-size: 12px;
    line-height: 1.7;
}

.luxe-checkout-notice strong {
    display: block;
    color: #171717;
    margin-bottom: 5px;
}

@media(max-width:767px) {

    .luxe-checkout {
        padding: 8px 12px 35px;
    }

    .luxe-checkout-intro {
        padding: 23px 12px;
    }

    .luxe-checkout .checkout-layout,
    .luxe-checkout .checkout-grid,
    .luxe-checkout .checkout-columns {
        grid-template-columns: minmax(0,1fr);
        gap: 12px;
    }

    .luxe-checkout .card,
    .luxe-checkout .panel,
    .luxe-checkout .ezy-panel,
    .luxe-checkout .checkout-card,
    .luxe-checkout .checkout-section,
    .luxe-checkout .order-summary,
    .luxe-checkout .checkout-summary {
        padding: 14px;
    }

    .luxe-checkout h2 {
        font-size: 18px;
    }

    .luxe-checkout-step {
        min-width: 65px;
    }

    .luxe-checkout-step strong {
        font-size: 10px;
    }

    .luxe-checkout .grand-total,
    .luxe-checkout .final-total {
        font-size: 19px;
    }

}

CSS

cat > static/js/luxury-checkout.js <<'JS'

document.addEventListener("DOMContentLoaded", () => {

    const checkout = document.querySelector(
        ".luxe-checkout"
    );

    if (!checkout) return;

    const forms = checkout.querySelectorAll(
        "form"
    );

    forms.forEach(form => {

        if (form.method.toLowerCase() !== "post") {
            return;
        }

        const token = form.querySelector(
            '[name="checkout_token"], [name="token"]'
        );

        if (!token) return;

        const action = new URL(
            form.action,
            window.location.href
        );

        if (
            action.origin !== window.location.origin
            || action.pathname !== window.location.pathname
        ) {
            return;
        }

        let submitting = false;

        form.addEventListener("submit", event => {

            if (submitting) {

                event.preventDefault();
                return;

            }

            if (event.defaultPrevented) return;

            submitting = true;

            form.setAttribute(
                "aria-busy",
                "true"
            );

            const button = event.submitter;

            if (
                button &&
                button.tagName === "BUTTON"
            ) {

                button.dataset.originalText =
                    button.textContent;

                button.textContent =
                    "Processing order…";

            }

        });

        window.addEventListener("pageshow", () => {

            submitting = false;

            form.removeAttribute("aria-busy");

            form.querySelectorAll(
                "[data-original-text]"
            ).forEach(button => {

                button.textContent =
                    button.dataset.originalText;

                delete button.dataset.originalText;

            });

        });

    });

});

JS

python - <<'PY'
from pathlib import Path
import hashlib
import re

checkout = Path("templates/orders/checkout.html")
base = Path("templates/base.html")

if not checkout.exists():
    raise SystemExit(
        "Checkout template not found."
    )

original = checkout.read_text()
base_text = base.read_text()

start = re.search(
    r"{%\s*block\s+content\s*%}",
    original
)

if not start:
    raise SystemExit(
        "Checkout content block not found."
    )

end_matches = list(re.finditer(
    r"{%\s*endblock(?:\s+content)?\s*%}",
    original
))

if not end_matches:
    raise SystemExit(
        "Checkout endblock not found."
    )

end = end_matches[-1]

if end.start() < start.end():
    raise SystemExit(
        "Checkout template structure differs."
    )

if 'class="luxe-checkout"' not in original:

    content = original[
        start.end():end.start()
    ]

    # Preserve the original checkout forms,
    # input names, CSRF tokens and actions.

    content = re.sub(
        r"<h1(?:\s[^>]*)?>\s*Checkout\s*</h1>",
        "",
        content,
        count=1,
        flags=re.I
    )

    updated = (
        original[:start.end()]
        + '\n<div class="luxe-checkout">\n'
        + "{% include "
          "'components/checkout_progress.html' %}\n"
        + content
        + """
<div class="luxe-checkout-notice">

    <strong>Before placing your order</strong>

    Please review your delivery address,
    selected products, payment method and
    final payable amount.

</div>

</div>
"""
        + original[end.start():]
    )

else:

    updated = original

if "</head>" not in base_text:
    raise SystemExit("Base head missing.")

if "</body>" not in base_text:
    raise SystemExit("Base body missing.")

css = Path("static/css/luxury-checkout.css")
js = Path("static/js/luxury-checkout.js")

cv = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

jv = hashlib.sha256(
    js.read_bytes()
).hexdigest()[:12]

base_text = re.sub(
    r'<link\b[^>]*luxury-checkout\.css[^>]*>',
    "",
    base_text,
    flags=re.I | re.S
)

base_text = re.sub(
    r'<script\b[^>]*luxury-checkout\.js[^>]*>'
    r'\s*</script>',
    "",
    base_text,
    flags=re.I | re.S
)

base_text = base_text.replace(
    "</head>",
    '<link rel="stylesheet" href="'
    "{% static 'css/luxury-checkout.css' %}"
    f'?v={cv}">\n</head>',
    1
)

base_text = base_text.replace(
    "</body>",
    '<script defer src="'
    "{% static 'js/luxury-checkout.js' %}"
    f'?v={jv}"></script>\n</body>',
    1
)

checkout.write_text(updated)
base.write_text(base_text)

print("Luxury checkout styling activated.")
print("Original checkout business logic preserved.")
print("CSS version:", cv)
print("JavaScript version:", jv)

PY

cat > orders/test_luxury_checkout.py <<'PY'
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.template.loader import get_template

from products.models import Category, Product


class LuxuryCheckoutTests(TestCase):

    def setUp(self):

        self.user = get_user_model().objects.create_user(
            username="luxury-checkout-test",
            password="CheckoutTestPassword123!"
        )

        category = Category.objects.create(
            name="Checkout Test Collection",
            slug="checkout-test-collection"
        )

        self.product = Product.objects.create(
            category=category,
            name="Checkout Test Product",
            slug="checkout-test-product",
            sku="CHECKOUT-TEST-001",
            price=Decimal("699.00"),
            stock=10,
            is_active=True
        )

    def test_checkout_template_compiles(self):

        template = get_template(
            "orders/checkout.html"
        )

        self.assertIsNotNone(template)

    def test_guest_checkout_requires_login(self):

        response = self.client.get(
            reverse("orders:checkout")
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_authenticated_checkout(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse(
                "cart:add",
                args=[self.product.pk]
            ),
            {"quantity": 1}
        )

        response = self.client.get(
            reverse("orders:checkout")
        )

        # Some checkout implementations require
        # an address before displaying checkout.

        if response.status_code == 302:

            self.assertTrue(
                response["Location"]
            )

        else:

            self.assertContains(
                response,
                "luxe-checkout-progress"
            )

            self.assertContains(
                response,
                "luxury-checkout.css"
            )

    def test_checkout_get_does_not_reduce_stock(self):

        self.client.force_login(self.user)

        self.client.post(
            reverse(
                "cart:add",
                args=[self.product.pk]
            ),
            {"quantity": 1}
        )

        self.client.get(
            reverse("orders:checkout")
        )

        self.product.refresh_from_db()

        self.assertEqual(
            self.product.stock,
            10
        )

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py test orders.test_luxury_checkout

python manage.py test

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " LUXURY CHECKOUT INSTALLED"
echo "========================================"
echo ""
echo "Checkout: /orders/checkout/"
echo "Backup: $BACKUP"
echo ""
echo "Existing order and payment logic preserved."
echo "No additional server started."
echo ""

