#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/premium-tracking-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r orders templates static "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p orders/templatetags
mkdir -p templates/components
mkdir -p static/css

touch orders/templatetags/__init__.py

cat > orders/templatetags/premium_tracking.py <<'PY'
from django import template

register = template.Library()


STAGES = [

    ("pending", "Order Placed",
     "Your order has been received."),

    ("confirmed", "Confirmed",
     "Your order has been confirmed."),

    ("processing", "Processing",
     "Your products are being prepared."),

    ("packed", "Packed",
     "Your order has been packed."),

    ("shipped", "Shipped",
     "Your order has been dispatched."),

    ("out_for_delivery", "Out for Delivery",
     "Your order is on its final delivery journey."),

    ("delivered", "Delivered",
     "Your order has been delivered."),

]


@register.inclusion_tag(
    "components/premium_tracking.html"
)
def premium_tracking(order):

    if order is None:
        return {}

    status = order.status

    terminal = status in {
        "cancelled",
        "returned"
    }

    stage_codes = [
        stage[0]
        for stage in STAGES
    ]

    current = (
        stage_codes.index(status)
        if status in stage_codes
        else -1
    )

    timeline = []

    if not terminal and current >= 0:

        for index, stage in enumerate(STAGES):

            if index < current:

                state = "completed"

            elif index == current:

                state = "current"

            else:

                state = "upcoming"

            timeline.append({

                "code": stage[0],

                "title": stage[1],

                "description": stage[2],

                "state": state,

            })

    return {

        "order": order,

        "timeline": timeline,

        "terminal": terminal,

        "unknown_status": (
            current < 0 and not terminal
        ),

    }

PY

cat > templates/components/premium_tracking.html <<'HTML'

{% if order %}

<section class="luxe-tracking-panel">

    <div class="luxe-tracking-heading">

        <span class="luxe-tracking-eyebrow">

            YOUR ORDER JOURNEY

        </span>

        <h2>Track Your Order.</h2>

        <p>
            Follow the progress of your purchase.
        </p>

    </div>

    <div class="luxe-tracking-reference">

        <div>

            <small>Order Number</small>

            <strong>
                {{ order.order_number }}
            </strong>

        </div>

        <span class="luxe-tracking-badge
                     status-{{ order.status }}">

            {{ order.get_status_display }}

        </span>

    </div>

    {% if terminal %}

    <div class="luxe-tracking-terminal">

        {% if order.status == 'cancelled' %}

        <h3>Order Cancelled</h3>

        <p>
            This order is no longer being processed.
            Review your payment and refund information below.
        </p>

        {% elif order.status == 'returned' %}

        <h3>Order Returned</h3>

        <p>
            This order has been marked as returned.
            Review the payment and refund status separately.
        </p>

        {% endif %}

    </div>

    {% elif unknown_status %}

    <p class="luxe-tracking-muted">

        Current status:
        {{ order.get_status_display }}

    </p>

    {% else %}

    <ol class="luxe-tracking-timeline">

        {% for stage in timeline %}

        <li class="luxe-tracking-stage {{ stage.state }}"
            {% if stage.state == 'current' %}
                aria-current="step"
            {% endif %}>

            <div class="luxe-tracking-marker">

                {% if stage.state == 'completed' %}

                    ✓

                {% elif stage.state == 'current' and stage.code == 'delivered' %}

                    ✓

                {% else %}

                    <span></span>

                {% endif %}

            </div>

            <div class="luxe-tracking-stage-info">

                <strong>
                    {{ stage.title }}
                </strong>

                {% if stage.state != 'upcoming' %}

                <p>
                    {{ stage.description }}
                </p>

                {% endif %}

                {% if stage.state == 'current' %}

                <span class="luxe-tracking-current">

                    CURRENT STATUS

                </span>

                {% endif %}

            </div>

        </li>

        {% endfor %}

    </ol>

    {% endif %}

    <div class="luxe-tracking-information">

        <div>

            <small>Order Date</small>

            <strong>
                {{ order.created_at|date:"d M Y" }}
            </strong>

        </div>

        <div>

            <small>Payment Method</small>

            <strong>
                {{ order.get_payment_method_display }}
            </strong>

        </div>

        <div>

            <small>Payment Status</small>

            <strong class="payment-{{ order.payment_status }}">

                {{ order.get_payment_status_display }}

            </strong>

        </div>

        <div>

            <small>Order Total</small>

            <strong>
                ₹{{ order.total }}
            </strong>

        </div>

    </div>

    {% if order.courier_name or order.tracking_number %}

    <div class="luxe-tracking-courier">

        <h3>Shipment Information</h3>

        {% if order.courier_name %}

        <div>

            <small>Courier Partner</small>

            <strong>
                {{ order.courier_name }}
            </strong>

        </div>

        {% endif %}

        {% if order.tracking_number %}

        <div>

            <small>Tracking Number</small>

            <strong class="luxe-tracking-number">

                {{ order.tracking_number }}

            </strong>

        </div>

        {% endif %}

        <p>

            Use the tracking number with the assigned
            courier for additional shipment information.

        </p>

    </div>

    {% endif %}

    <div class="luxe-tracking-note">

        Tracking reflects the latest status recorded
        by EZY Smart Shop.

    </div>

</section>

{% endif %}

HTML

cat > templates/components/order_history_intro.html <<'HTML'

<section class="luxe-orders-intro">

    <span class="luxe-tracking-eyebrow">

        YOUR PURCHASE COLLECTION

    </span>

    <h1>My Orders.</h1>

    <p>

        Discover your purchases and follow
        every step of their journey.

    </p>

    <span lang="ar" dir="rtl">

        طلباتك

    </span>

</section>

HTML

cat > static/css/premium-tracking.css <<'CSS'

.luxe-orders-page {
    max-width: 1180px;
    margin: 0 auto;
    padding: 12px 15px 35px;
    color: #171717;
}

.luxe-orders-intro {
    text-align: center;
    background: linear-gradient(
        125deg,
        #E8D9CA,
        #F6EFE8
    );
    padding: 30px 18px;
    border-radius: 14px;
    margin: 10px 0 22px;
}

.luxe-tracking-eyebrow {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #80654C;
}

.luxe-orders-intro h1,
.luxe-tracking-heading h2 {
    font-family: Georgia, serif;
    font-weight: 400;
    letter-spacing: -.8px;
    color: #171717;
}

.luxe-orders-intro h1 {
    font-size: clamp(30px,5vw,48px);
    margin: 12px 0;
}

.luxe-orders-intro p,
.luxe-tracking-heading p {
    color: #65584C;
    font-size: 13px;
    line-height: 1.6;
}

.luxe-orders-intro [lang="ar"] {
    color: #80654C;
    font-size: 15px;
}

.luxe-tracking-panel {
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 14px;
    padding: 22px;
    margin: 15px 0 25px;
}

.luxe-tracking-heading {
    margin-bottom: 22px;
}

.luxe-tracking-heading h2 {
    font-size: clamp(25px,4vw,36px);
    margin: 10px 0;
}

.luxe-tracking-reference {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    padding: 15px;
    background: #F4EEE8;
    border-radius: 9px;
}

.luxe-tracking-reference small,
.luxe-tracking-information small,
.luxe-tracking-courier small {
    display: block;
    color: #746E68;
    font-size: 11px;
    margin-bottom: 6px;
}

.luxe-tracking-reference strong {
    font-size: 13px;
    overflow-wrap: anywhere;
}

.luxe-tracking-badge {
    display: inline-block;
    padding: 7px 10px;
    border-radius: 5px;
    background: #E8D7C5;
    color: #65513D;
    font-size: 11px;
    font-weight: 600;
}

.luxe-tracking-badge.status-delivered {
    background: #E9F3EB;
    color: #387056;
}

.luxe-tracking-badge.status-cancelled,
.luxe-tracking-badge.status-returned {
    background: #F8EAE7;
    color: #A63B32;
}

.luxe-tracking-timeline {
    list-style: none;
    padding: 0;
    margin: 30px 0;
}

.luxe-tracking-stage {
    position: relative;
    display: flex;
    gap: 17px;
    min-height: 76px;
    padding-bottom: 15px;
}

.luxe-tracking-stage:not(:last-child)::after {
    content: "";
    position: absolute;
    top: 32px;
    bottom: 0;
    left: 15px;
    width: 2px;
    background: #E6DED5;
}

.luxe-tracking-stage.completed::after {
    background: #B59A7B;
}

.luxe-tracking-marker {
    position: relative;
    z-index: 1;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: #F0EAE4;
    color: #746E68;
    font-size: 15px;
    font-weight: 700;
}

.luxe-tracking-marker > span {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: currentColor;
}

.luxe-tracking-stage.completed
.luxe-tracking-marker {
    background: #E5D5C5;
    color: #65513D;
}

.luxe-tracking-stage.current
.luxe-tracking-marker {
    background: #171717;
    color: #FFFFFF;
    outline: 4px solid #EADDD0;
}

.luxe-tracking-stage-info {
    min-width: 0;
    padding-top: 6px;
}

.luxe-tracking-stage-info strong {
    font-size: 14px;
    color: #171717;
}

.luxe-tracking-stage.upcoming
.luxe-tracking-stage-info strong {
    color: #746E68;
    font-weight: 400;
}

.luxe-tracking-stage-info p {
    font-size: 12px;
    color: #655E57;
    line-height: 1.6;
    margin: 6px 0;
}

.luxe-tracking-current {
    display: inline-block;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 1px;
    color: #80654C;
    margin-top: 6px;
}

.luxe-tracking-information {
    display: grid;
    grid-template-columns:
        repeat(2,minmax(0,1fr));
    gap: 12px;
    margin: 20px 0;
}

.luxe-tracking-information > div {
    padding: 14px;
    background: #FCFBF9;
    border: 1px solid #EBE5DF;
    border-radius: 8px;
}

.luxe-tracking-information strong {
    font-size: 13px;
    overflow-wrap: anywhere;
}

.luxe-tracking-information .payment-paid {
    color: #387056;
}

.luxe-tracking-information .payment-failed {
    color: #A63B32;
}

.luxe-tracking-courier {
    background: #F4EEE8;
    border-radius: 10px;
    padding: 18px;
    margin-top: 20px;
}

.luxe-tracking-courier h3 {
    font-size: 15px;
    margin: 0 0 16px;
}

.luxe-tracking-courier > div {
    margin: 14px 0;
}

.luxe-tracking-courier strong {
    font-size: 13px;
}

.luxe-tracking-number {
    overflow-wrap: anywhere;
    user-select: all;
}

.luxe-tracking-courier p,
.luxe-tracking-note,
.luxe-tracking-muted {
    font-size: 11px;
    line-height: 1.7;
    color: #746E68;
}

.luxe-tracking-note {
    margin-top: 18px;
    text-align: center;
}

.luxe-tracking-terminal {
    padding: 18px;
    margin: 20px 0;
    border-radius: 9px;
    background: #F8EAE7;
    color: #85443D;
}

.luxe-tracking-terminal h3 {
    font-size: 17px;
    margin: 0 0 10px;
}

.luxe-tracking-terminal p {
    font-size: 12px;
    line-height: 1.7;
}

.luxe-orders-page .order-card,
.luxe-orders-page .order-summary,
.luxe-orders-page .ezy-panel,
.luxe-orders-page .card,
.luxe-orders-page .panel {
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    box-shadow: none;
    padding: 18px;
    margin-bottom: 15px;
}

.luxe-orders-page table {
    width: 100%;
    border-collapse: collapse;
}

.luxe-orders-page th,
.luxe-orders-page td {
    text-align: left;
    padding: 12px 8px;
    border-bottom: 1px solid #EBE5DF;
    font-size: 12px;
    overflow-wrap: anywhere;
}

.luxe-orders-page th {
    background: #F4EEE8;
    color: #65584C;
}

.luxe-orders-page button[type="submit"] {
    min-height: 44px;
    padding: 11px 15px;
    border: 0;
    border-radius: 7px;
    background: #171717;
    color: #FFFFFF;
    font-size: 12px;
    cursor: pointer;
}

.luxe-orders-page textarea {
    box-sizing: border-box;
    max-width: 100%;
    border: 1px solid #DED6CE;
    border-radius: 8px;
    padding: 12px;
    font-size: 16px;
}

.luxe-orders-page :focus-visible {
    outline: 2px solid #80654C;
    outline-offset: 3px;
}

@media(max-width:767px) {

    .luxe-orders-page {
        padding: 8px 12px 30px;
    }

    .luxe-orders-intro {
        padding: 24px 12px;
    }

    .luxe-tracking-panel {
        padding: 15px;
    }

    .luxe-tracking-reference {
        padding: 12px;
    }

    .luxe-tracking-stage {
        gap: 13px;
        min-height: 65px;
    }

    .luxe-tracking-information {
        gap: 8px;
    }

    .luxe-tracking-information > div {
        padding: 12px;
    }

    .luxe-orders-page .order-card,
    .luxe-orders-page .ezy-panel,
    .luxe-orders-page .card {
        padding: 13px;
    }

    .luxe-orders-page table {
        display: block;
        overflow-x: auto;
    }

}

@media print {

    .luxe-tracking-panel {
        break-inside: avoid;
    }

}

CSS

python - <<'PY'
from pathlib import Path
import hashlib
import re

base = Path("templates/base.html")

detail = Path("templates/orders/detail.html")

history_candidates = [

    Path("templates/orders/history.html"),

    Path("templates/orders/list.html"),

    Path("templates/orders/order_list.html"),

]

history = next(
    (
        path for path in history_candidates
        if path.exists()
    ),
    None
)

if not detail.exists():

    raise SystemExit(
        "Order detail template not found. "
        "Run: ls templates/orders"
    )

if history is None:

    raise SystemExit(
        "Order history template not found. "
        "Run: ls templates/orders"
    )


def wrap_content(text, intro):

    if 'class="luxe-orders-page"' in text:
        return text

    start = re.search(
        r"{%\s*block\s+content\s*%}",
        text
    )

    if not start:

        raise SystemExit(
            "Content block not found."
        )

    tags = re.finditer(
        r"{%\s*(block|endblock)\b[^%]*%}",
        text[start.end():]
    )

    depth = 1
    end = None

    for tag in tags:

        if tag.group(1) == "block":
            depth += 1
        else:
            depth -= 1

        if depth == 0:

            end = start.end() + tag.start()
            break

    if end is None:

        raise SystemExit(
            "Matching content endblock not found."
        )

    return (

        text[:start.end()]

        + '\n<div class="luxe-orders-page">\n'

        + intro

        + "\n"

        + text[start.end():end]

        + "\n</div>\n"

        + text[end:]

    )


detail_text = detail.read_text()

history_text = history.read_text()

base_text = base.read_text()

if "</head>" not in base_text:

    raise SystemExit(
        "Base template head not found."
    )

detail_text = wrap_content(

    detail_text,

    "{% load premium_tracking %}\n"
    "{% premium_tracking order %}"

)

history_text = wrap_content(

    history_text,

    "{% include "
    "'components/order_history_intro.html' %}"

)

css = Path(
    "static/css/premium-tracking.css"
)

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

base_text = re.sub(

    r'<link\b[^>]*premium-tracking\.css[^>]*>',

    "",

    base_text,

    flags=re.I | re.S

)

link = (

    '<link rel="stylesheet" href="'

    "{% static 'css/premium-tracking.css' %}"

    f'?v={version}">'

)

base_text = base_text.replace(

    "</head>",

    link + "\n</head>",

    1

)

detail.write_text(detail_text)

history.write_text(history_text)

base.write_text(base_text)

print("Order detail:", detail)

print("Order history:", history)

print("CSS version:", version)

print("Premium order tracking activated.")

PY

cat > orders/test_premium_tracking.py <<'PY'
from types import SimpleNamespace

from django.test import SimpleTestCase
from django.template.loader import get_template

from orders.templatetags.premium_tracking import (
    premium_tracking
)


class PremiumTrackingTests(SimpleTestCase):

    def test_pending_order(self):

        result = premium_tracking(
            SimpleNamespace(status="pending")
        )

        self.assertEqual(
            result["timeline"][0]["state"],
            "current"
        )

        self.assertEqual(
            result["timeline"][1]["state"],
            "upcoming"
        )

    def test_shipped_order(self):

        result = premium_tracking(
            SimpleNamespace(status="shipped")
        )

        stages = result["timeline"]

        self.assertEqual(
            stages[3]["state"],
            "completed"
        )

        self.assertEqual(
            stages[4]["state"],
            "current"
        )

        self.assertEqual(
            stages[5]["state"],
            "upcoming"
        )

    def test_delivered_order(self):

        result = premium_tracking(
            SimpleNamespace(status="delivered")
        )

        self.assertEqual(
            result["timeline"][-1]["state"],
            "current"
        )

        self.assertFalse(
            any(
                stage["state"] == "upcoming"
                for stage in result["timeline"]
            )
        )

    def test_cancelled_order(self):

        result = premium_tracking(
            SimpleNamespace(status="cancelled")
        )

        self.assertTrue(
            result["terminal"]
        )

        self.assertEqual(
            result["timeline"],
            []
        )

    def test_returned_order(self):

        result = premium_tracking(
            SimpleNamespace(status="returned")
        )

        self.assertTrue(
            result["terminal"]
        )

        self.assertEqual(
            result["timeline"],
            []
        )

    def test_unknown_status(self):

        result = premium_tracking(
            SimpleNamespace(status="unknown")
        )

        self.assertTrue(
            result["unknown_status"]
        )

    def test_tracking_template_compiles(self):

        template = get_template(
            "components/premium_tracking.html"
        )

        self.assertIsNotNone(template)

    def test_order_detail_template_compiles(self):

        template = get_template(
            "orders/detail.html"
        )

        self.assertIsNotNone(template)

PY

rollback() {

    echo ""
    echo "Verification failed."
    echo "Restoring previous templates."

    cp "$BACKUP/templates/base.html" \
       templates/base.html

    cp -r "$BACKUP/templates/orders/." \
          templates/orders/

    echo "Previous order templates restored."
    echo "Backup: $BACKUP"

}

if ! python manage.py check; then

    rollback
    exit 1

fi

if ! python manage.py test orders.test_premium_tracking; then

    rollback
    exit 1

fi

if ! python manage.py test; then

    rollback
    exit 1

fi

if ! python manage.py collectstatic --noinput; then

    rollback
    exit 1

fi

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PREMIUM ORDER TRACKING INSTALLED"
echo "========================================"
echo ""
echo "Backup: $BACKUP"
echo ""
echo "Existing order management preserved."
echo "Open Profile > My Orders."
echo "No additional server started."
echo ""

