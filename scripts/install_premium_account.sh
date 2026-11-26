#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/premium-account-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r accounts templates static "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p templates/accounts
mkdir -p static/css

cat > accounts/premium.py <<'PY'
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import reverse, NoReverseMatch
from django.views.decorators.cache import never_cache
from django.db.models import Count, Q

from orders.models import Order
from wishlist.models import WishlistItem
from accounts.models import Address


def optional_url(*names):

    for name in names:

        try:
            return reverse(name)

        except NoReverseMatch:
            continue

    return ""


@login_required
@never_cache
def premium_account(request):

    user = request.user

    orders = Order.objects.filter(
        user=user
    )

    statistics = orders.aggregate(

        total=Count("pk"),

        active=Count(
            "pk",
            filter=Q(
                status__in=[
                    "pending",
                    "confirmed",
                    "processing",
                    "packed",
                    "shipped",
                    "out_for_delivery"
                ]
            )
        ),

        delivered=Count(
            "pk",
            filter=Q(status="delivered")
        )

    )

    recent_orders = orders.order_by(
        "-created_at"
    )[:3]

    addresses = Address.objects.filter(
        user=user
    ).order_by(
        "-is_default",
        "-pk"
    )

    favourite_count = WishlistItem.objects.filter(
        user=user
    ).count()

    display_name = (
        user.get_full_name().strip()
        or user.username
    )

    links = {

        "profile": optional_url(
            "accounts:profile",
            "accounts:profile_edit"
        ),

        "addresses": optional_url(
            "accounts:addresses",
            "accounts:address_list"
        ),

        "address_add": optional_url(
            "accounts:address_add"
        ),

        "orders": optional_url(
            "orders:history",
            "orders:list"
        ),

        "loyalty": optional_url(
            "loyalty:dashboard",
            "loyalty:wallet",
            "loyalty:index"
        ),

        "support": optional_url(
            "support:index",
            "support:home",
            "support:contact"
        ),

        "password": optional_url(
            "accounts:password_change",
            "password_change"
        ),

        "preferences": optional_url(
            "notifications:preferences",
            "accounts:preferences"
        )

    }

    context = {

        "display_name": display_name,

        "avatar_letter":
            display_name[:1].upper(),

        "statistics": statistics,

        "recent_orders": recent_orders,

        "favourite_count": favourite_count,

        "address_count": addresses.count(),

        "default_address": addresses.filter(
            is_default=True
        ).first(),

        "links": links,

    }

    return render(
        request,
        "accounts/premium_dashboard.html",
        context
    )
PY

cat > templates/accounts/premium_dashboard.html <<'HTML'
{% extends 'base.html' %}
{% load static %}

{% block title %}
My Account | EZY Smart Shop
{% endblock %}

{% block content %}

<div class="ezy-container luxe-account">

    <section class="luxe-account-hero">

        <div class="luxe-account-avatar">

            {{ avatar_letter }}

        </div>

        <span class="luxe-account-eyebrow">

            YOUR PERSONAL STYLE SPACE

        </span>

        <h1>Hello, {{ display_name }}.</h1>

        <p>
            Welcome to your EZY collection.
        </p>

        <span class="luxe-account-arabic"
              lang="ar"
              dir="rtl">

            أهلاً بك

        </span>

        {% if links.profile %}

        <a class="luxe-account-edit"
           href="{{ links.profile }}">

            Edit Profile

        </a>

        {% endif %}

    </section>

    <section class="luxe-account-stats"
             aria-label="Order statistics">

        <div>

            <strong>{{ statistics.total }}</strong>

            <span>Total Orders</span>

        </div>

        <div>

            <strong>{{ statistics.active }}</strong>

            <span>Active Orders</span>

        </div>

        <div>

            <strong>{{ statistics.delivered }}</strong>

            <span>Delivered</span>

        </div>

    </section>

    <div class="luxe-account-layout">

        <main class="luxe-account-main">

            <section class="luxe-account-panel">

                <div class="luxe-account-heading">

                    <h2>My Shopping</h2>

                </div>

                <div class="luxe-account-menu">

                    {% if links.orders %}

                    <a href="{{ links.orders }}">

                        <span class="luxe-account-icon">

                            {% include 'components/icon.html' with name='box' %}

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>My Orders</strong>

                            <small>
                                Track and manage purchases
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                    <a href="{% url 'wishlist:detail' %}">

                        <span class="luxe-account-icon">

                            {% include 'components/icon.html' with name='heart' %}

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>My Favourites</strong>

                            <small>
                                {{ favourite_count }} saved items
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    <a href="{% url 'cart:detail' %}">

                        <span class="luxe-account-icon">

                            {% include 'components/icon.html' with name='bag' %}

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>Shopping Bag</strong>

                            <small>
                                Review your selected products
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% if links.loyalty %}

                    <a href="{{ links.loyalty }}">

                        <span class="luxe-account-icon">

                            <span aria-hidden="true">☆</span>

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>EZY Rewards</strong>

                            <small>
                                View your loyalty account
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                </div>

            </section>

            <section class="luxe-account-panel">

                <div class="luxe-account-heading">

                    <h2>Account Settings</h2>

                </div>

                <div class="luxe-account-menu">

                    {% if links.profile %}

                    <a href="{{ links.profile }}">

                        <span class="luxe-account-icon">

                            {% include 'components/icon.html' with name='user' %}

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>Personal Information</strong>

                            <small>
                                Manage your profile details
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                    {% if links.addresses or links.address_add %}

                    <a href="{% firstof links.addresses links.address_add %}">

                        <span class="luxe-account-icon">

                            <span aria-hidden="true">⌂</span>

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>Address Book</strong>

                            <small>
                                {{ address_count }} saved addresses
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                    {% if links.password %}

                    <a href="{{ links.password }}">

                        <span class="luxe-account-icon">

                            <span aria-hidden="true">⚿</span>

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>Account Security</strong>

                            <small>
                                Change your password
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                    {% if links.preferences %}

                    <a href="{{ links.preferences }}">

                        <span class="luxe-account-icon">

                            <span aria-hidden="true">⚙</span>

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>Preferences</strong>

                            <small>
                                Manage notification settings
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                    {% if links.support %}

                    <a href="{{ links.support }}">

                        <span class="luxe-account-icon">

                            <span aria-hidden="true">?</span>

                        </span>

                        <span class="luxe-account-menu-text">

                            <strong>Help & Support</strong>

                            <small>
                                Get assistance with your account
                            </small>

                        </span>

                        <span class="luxe-account-arrow">›</span>

                    </a>

                    {% endif %}

                </div>

            </section>

        </main>

        <aside class="luxe-account-sidebar">

            <section class="luxe-account-panel">

                <div class="luxe-account-heading">

                    <h2>Recent Orders</h2>

                    {% if links.orders %}

                    <a href="{{ links.orders }}">

                        View All →

                    </a>

                    {% endif %}

                </div>

                {% for order in recent_orders %}

                <a class="luxe-account-order"
                   href="{% url 'orders:detail' order.order_number %}">

                    <div class="luxe-account-order-top">

                        <strong>
                            #{{ order.order_number }}
                        </strong>

                        <span class="luxe-order-status
                                     status-{{ order.status }}">

                            {{ order.get_status_display }}

                        </span>

                    </div>

                    <div class="luxe-account-order-bottom">

                        <small>
                            {{ order.created_at|date:"d M Y" }}
                        </small>

                        <strong>₹{{ order.total }}</strong>

                    </div>

                </a>

                {% empty %}

                <div class="luxe-account-empty">

                    <p>No orders yet.</p>

                    <a href="{% url 'products:list' %}">

                        Discover Collection →

                    </a>

                </div>

                {% endfor %}

            </section>

            <section class="luxe-account-panel">

                <div class="luxe-account-heading">

                    <h2>Delivery Address</h2>

                </div>

                {% if default_address %}

                <span class="luxe-address-label">

                    DEFAULT ADDRESS

                </span>

                <div class="luxe-account-address">

                    <strong>
                        {{ default_address.full_name }}
                    </strong>

                    <p>

                        {{ default_address.address_line1 }}

                        {% if default_address.address_line2 %}

                            <br>
                            {{ default_address.address_line2 }}

                        {% endif %}

                        <br>
                        {{ default_address.city }},
                        {{ default_address.state }}

                        <br>
                        {{ default_address.pincode }}

                    </p>

                </div>

                {% else %}

                <p class="luxe-account-muted">

                    No default delivery address selected.

                </p>

                {% endif %}

                {% if links.addresses %}

                <a class="luxe-account-outline"
                   href="{{ links.addresses }}">

                    Manage Addresses

                </a>

                {% elif links.address_add %}

                <a class="luxe-account-outline"
                   href="{{ links.address_add }}">

                    Add Address

                </a>

                {% endif %}

            </section>

            <section class="luxe-account-panel">

                <div class="luxe-account-heading">

                    <h2>My Account</h2>

                </div>

                <p class="luxe-account-muted">

                    {{ request.user.email|default:"Email not provided" }}

                </p>

                <p class="luxe-account-muted">

                    Member since
                    {{ request.user.date_joined|date:"F Y" }}

                </p>

                <form method="post"
                      action="{% url 'accounts:logout' %}">

                    {% csrf_token %}

                    <button type="submit"
                            class="luxe-account-logout">

                        Sign Out

                    </button>

                </form>

            </section>

        </aside>

    </div>

    <footer class="luxe-account-footer">

        <strong>EZY SMART SHOP</strong>

        <p>Your style. Your space.</p>

    </footer>

</div>

{% endblock %}
HTML

cat > static/css/premium-account.css <<'CSS'

.luxe-account {
    padding-bottom: 35px;
    color: #171717;
}

.luxe-account-hero {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    background: linear-gradient(
        125deg,
        #E8D9CA,
        #F6EFE8
    );
    padding: 32px 18px;
    margin: 15px 0;
    border-radius: 14px;
}

.luxe-account-avatar {
    display: grid;
    place-items: center;
    width: 82px;
    height: 82px;
    border-radius: 50%;
    background: #171717;
    color: #FFFFFF;
    font-family: Georgia, serif;
    font-size: 34px;
    margin-bottom: 18px;
    border: 4px solid #F6EFE8;
}

.luxe-account-eyebrow {
    font-size: 9px;
    letter-spacing: 2px;
    font-weight: 700;
    color: #80654C;
}

.luxe-account-hero h1 {
    font-family: Georgia, serif;
    font-weight: 400;
    font-size: clamp(27px,5vw,44px);
    letter-spacing: -.8px;
    margin: 12px 0 5px;
    overflow-wrap: anywhere;
    max-width: 100%;
}

.luxe-account-hero p {
    color: #65584C;
    font-size: 13px;
    margin: 8px 0;
}

.luxe-account-arabic {
    color: #80654C;
    font-size: 15px;
}

.luxe-account-edit {
    display: inline-block;
    margin-top: 18px;
    padding: 11px 22px;
    background: #171717;
    color: #FFFFFF;
    border-radius: 7px;
    text-decoration: none;
    font-size: 12px;
}

.luxe-account-stats {
    display: grid;
    grid-template-columns:
        repeat(3,minmax(0,1fr));
    gap: 10px;
    margin: 20px 0;
}

.luxe-account-stats > div {
    text-align: center;
    padding: 18px 8px;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 10px;
}

.luxe-account-stats strong {
    display: block;
    font-size: 25px;
    margin-bottom: 7px;
}

.luxe-account-stats span {
    display: block;
    color: #746E68;
    font-size: 11px;
}

.luxe-account-layout {
    display: grid;
    grid-template-columns:
        minmax(0,1.3fr)
        minmax(280px,1fr);
    gap: 20px;
    align-items: start;
}

.luxe-account-main,
.luxe-account-sidebar {
    min-width: 0;
}

.luxe-account-panel {
    padding: 18px;
    margin-bottom: 15px;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    background: #FFFFFF;
}

.luxe-account-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 15px;
}

.luxe-account-heading h2 {
    font-size: 18px;
    margin: 0;
    letter-spacing: -.4px;
}

.luxe-account-heading a {
    font-size: 11px;
    color: #80654C;
    text-decoration: none;
}

.luxe-account-menu > a {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 0;
    text-decoration: none;
    color: #171717;
}

.luxe-account-menu > a + a {
    border-top: 1px solid #EBE5DF;
}

.luxe-account-icon {
    display: grid;
    place-items: center;
    width: 44px;
    height: 44px;
    flex-shrink: 0;
    background: #F3ECE4;
    color: #80654C;
    border-radius: 10px;
    font-size: 23px;
}

.luxe-account-icon svg {
    width: 21px;
    height: 21px;
}

.luxe-account-menu-text {
    display: block;
    min-width: 0;
    flex: 1;
}

.luxe-account-menu-text strong {
    display: block;
    font-size: 13px;
    margin-bottom: 5px;
}

.luxe-account-menu-text small {
    display: block;
    color: #746E68;
    font-size: 11px;
    line-height: 1.5;
}

.luxe-account-arrow {
    font-size: 25px;
    color: #80654C;
}

.luxe-account-order {
    display: block;
    padding: 14px 0;
    color: #171717;
    text-decoration: none;
    border-bottom: 1px solid #EBE5DF;
}

.luxe-account-order:last-child {
    border-bottom: 0;
}

.luxe-account-order-top,
.luxe-account-order-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
}

.luxe-account-order-top > strong {
    font-size: 11px;
    overflow-wrap: anywhere;
}

.luxe-account-order-bottom {
    margin-top: 12px;
}

.luxe-account-order-bottom small {
    color: #746E68;
    font-size: 11px;
}

.luxe-account-order-bottom strong {
    font-size: 14px;
}

.luxe-order-status {
    display: inline-block;
    padding: 5px 8px;
    background: #F0E5DA;
    color: #80654C;
    border-radius: 5px;
    font-size: 10px;
}

.luxe-order-status.status-delivered {
    background: #E9F3EB;
    color: #387056;
}

.luxe-order-status.status-cancelled,
.luxe-order-status.status-returned {
    background: #F8EAE7;
    color: #A63B32;
}

.luxe-address-label {
    display: inline-block;
    background: #F0E5DA;
    color: #80654C;
    font-size: 9px;
    font-weight: 700;
    padding: 6px 9px;
    border-radius: 5px;
}

.luxe-account-address {
    margin: 15px 0;
    font-size: 13px;
    line-height: 1.7;
}

.luxe-account-address p {
    color: #655E57;
}

.luxe-account-outline,
.luxe-account-logout {
    display: block;
    box-sizing: border-box;
    width: 100%;
    padding: 13px;
    background: #FFFFFF;
    border: 1px solid #DED6CE;
    border-radius: 7px;
    text-align: center;
    text-decoration: none;
    color: #171717;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
}

.luxe-account-logout {
    color: #A63B32;
    margin-top: 20px;
}

.luxe-account-muted {
    color: #746E68;
    font-size: 12px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.luxe-account-empty {
    padding: 20px 5px;
    text-align: center;
}

.luxe-account-empty p {
    color: #746E68;
    font-size: 13px;
}

.luxe-account-empty a {
    color: #80654C;
    text-decoration: none;
    font-size: 12px;
}

.luxe-account-footer {
    text-align: center;
    padding: 25px 10px;
    color: #80654C;
}

.luxe-account-footer strong {
    font-size: 11px;
    letter-spacing: 3px;
}

.luxe-account-footer p {
    font-size: 11px;
}

.luxe-account :focus-visible {
    outline: 2px solid #80654C;
    outline-offset: 3px;
}

@media(max-width:767px) {

    .luxe-account-layout {
        grid-template-columns:
            minmax(0,1fr);
        gap: 0;
    }

    .luxe-account-hero {
        padding: 25px 12px;
    }

    .luxe-account-avatar {
        width: 70px;
        height: 70px;
        font-size: 28px;
    }

    .luxe-account-stats {
        gap: 7px;
    }

    .luxe-account-stats strong {
        font-size: 22px;
    }

    .luxe-account-stats span {
        font-size: 10px;
    }

    .luxe-account-panel {
        padding: 14px;
    }

    .luxe-account-heading h2 {
        font-size: 17px;
    }

}

CSS

python - <<'PY'
from pathlib import Path
import re
import hashlib

urls = Path("accounts/urls.py")
base = Path("templates/base.html")

urls_text = urls.read_text()
base_text = base.read_text()

if "premium_account" not in urls_text:

    pattern = (
        r'(path\(\s*["\'][^"\']*["\']\s*,'
        r'\s*)([\w.]+)'
        r'(\s*,\s*name\s*=\s*'
        r'["\']dashboard["\']\s*\))'
    )

    updated, count = re.subn(
        pattern,
        r'\g<1>premium_account\g<3>',
        urls_text,
        count=1
    )

    if count != 1:

        raise SystemExit(
            "Dashboard route differs. "
            "Send accounts/urls.py."
        )

    urls_text = (
        updated
        + "\n"
    )

    # Insert the import after any future imports.
    import ast

    tree = ast.parse(urls_text)

    lines = urls_text.splitlines(keepends=True)

    position = 0

    for node in tree.body:

        if (
            isinstance(node, ast.ImportFrom)
            and node.module == "__future__"
        ):
            position = node.end_lineno

    lines.insert(
        position,
        "from accounts.premium import premium_account\n"
    )

    urls_text = "".join(lines)

if "</head>" not in base_text:

    raise SystemExit(
        "Base template head missing."
    )

css = Path("static/css/premium-account.css")

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

base_text = re.sub(
    r'<link\b[^>]*premium-account\.css[^>]*>',
    "",
    base_text,
    flags=re.I | re.S
)

link = (
    '<link rel="stylesheet" href="'
    "{% static 'css/premium-account.css' %}"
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

print("Premium customer dashboard activated.")
print("CSS version:", version)

PY

cat > accounts/test_premium_account.py <<'PY'
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Address


class PremiumAccountTests(TestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="premium-account-test",
            email="account@example.com",
            password="AccountTestPassword123!"
        )

        self.other_user = User.objects.create_user(
            username="premium-other-account",
            email="other@example.com",
            password="OtherTestPassword123!"
        )

    def test_guest_requires_login(self):

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_authenticated_dashboard(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertContains(
            response,
            "luxe-account-hero"
        )

        self.assertContains(
            response,
            self.user.username
        )

    def test_empty_account_statistics(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertEqual(
            response.context["statistics"]["total"],
            0
        )

        self.assertEqual(
            response.context["favourite_count"],
            0
        )

    def test_private_account_information(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertNotContains(
            response,
            self.other_user.email
        )

    def test_private_cache_control(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertIn(
            "no-store",
            response.headers.get(
                "Cache-Control", ""
            )
        )

    def test_address_isolation(self):

        Address.objects.create(
            user=self.other_user,
            full_name="Private Address Owner",
            phone="9876543210",
            address_line1="Private Test Address",
            city="Kozhikode",
            district="Kozhikode",
            state="Kerala",
            pincode="673001",
            country="India",
            is_default=True
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:dashboard")
        )

        self.assertNotContains(
            response,
            "Private Test Address"
        )

        self.assertEqual(
            response.context["address_count"],
            0
        )

PY

echo ""
echo "Running Django verification..."

# Restore the previous account route and base
# template if verification fails.

rollback() {

    echo ""
    echo "Verification failed. Restoring previous files."

    cp "$BACKUP/accounts/urls.py" accounts/urls.py

    cp "$BACKUP/templates/base.html" templates/base.html

    echo "Previous dashboard route restored."
    echo "New inactive files remain available for debugging."

}

if ! python manage.py check; then
    rollback
    exit 1
fi

if ! python manage.py test accounts.test_premium_account; then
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

python manage.py shell <<'PY'
from django.urls import reverse

print(
    "Customer dashboard:",
    reverse("accounts:dashboard")
)
PY

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " PREMIUM CUSTOMER ACCOUNT INSTALLED"
echo "========================================"
echo ""
echo "Backup: $BACKUP"
echo "Open the Profile tab in your browser."
echo "No additional server started."
echo ""

