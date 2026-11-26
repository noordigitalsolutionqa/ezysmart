#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

umask 077

echo "========================================"
echo " EZY SMART SHOP"
echo " LEGAL AND BUSINESS POLICIES"
echo "========================================"

python manage.py check
python manage.py test

BACKUP="backups/legal-pages-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"

cp -r core config templates static "$BACKUP/"

echo "Backup: $BACKUP"

mkdir -p templates/legal
mkdir -p static/css
mkdir -p docs/legal
mkdir -p core/management/commands

touch core/management/__init__.py
touch core/management/commands/__init__.py

# ========================================
# BUSINESS INFORMATION CONFIGURATION
# ========================================

cat > core/legal_config.py <<'PY'
import os


def business_information():

    return {

        "store_name": "Ezy Smart Shop",

        "legal_name": os.getenv(
            "EZY_LEGAL_NAME", ""
        ),

        "business_address": os.getenv(
            "EZY_BUSINESS_ADDRESS", ""
        ),

        "support_email": os.getenv(
            "EZY_SUPPORT_EMAIL", ""
        ),

        "support_phone": os.getenv(
            "EZY_SUPPORT_PHONE", ""
        ),

        "grievance_officer": os.getenv(
            "EZY_GRIEVANCE_OFFICER", ""
        ),

        "grievance_email": os.getenv(
            "EZY_GRIEVANCE_EMAIL", ""
        ),

        "grievance_phone": os.getenv(
            "EZY_GRIEVANCE_PHONE", ""
        ),

        "gstin": os.getenv(
            "EZY_GSTIN", ""
        ),

        "return_days": os.getenv(
            "EZY_RETURN_DAYS", ""
        ),

        "refund_days": os.getenv(
            "EZY_REFUND_DAYS", ""
        ),

        "dispatch_days": os.getenv(
            "EZY_DISPATCH_DAYS", ""
        ),

        "support_hours": os.getenv(
            "EZY_SUPPORT_HOURS", ""
        ),

        "effective_date": os.getenv(
            "EZY_POLICY_EFFECTIVE_DATE", ""
        ),

        "policies_approved": (
            os.getenv(
                "EZY_POLICIES_APPROVED", "no"
            ).lower() == "yes"
        )

    }


def missing_business_information():

    business = business_information()

    required = [

        "legal_name",
        "business_address",
        "support_email",
        "support_phone",
        "grievance_officer",
        "grievance_email",
        "grievance_phone",
        "return_days",
        "refund_days",
        "dispatch_days",
        "support_hours",
        "effective_date"

    ]

    return [

        field

        for field in required

        if not business[field].strip()

    ]

PY

# ========================================
# POLICY CONTENT
# ========================================

cat > core/legal_content.py <<'PY'

POLICIES = {

    "about-us": {

        "title": "About Us",

        "subtitle": "Everyday style. Thoughtfully selected.",

        "sections": [

            (
                "Our Store",
                "Ezy Smart Shop is an independent online "
                "shopping store focused on fashion, "
                "accessories and everyday lifestyle products."
            ),

            (
                "Our Collection",
                "Our catalogue may include women's clothing, "
                "jewellery, handbags, footwear, beauty "
                "products and fashion accessories."
            ),

            (
                "Our Approach",
                "We aim to provide clear product information, "
                "transparent pricing and accessible "
                "customer support."
            )

        ]

    },

    "contact-us": {

        "title": "Contact Us",

        "subtitle": "We are here to help.",

        "sections": [

            (
                "Customer Support",
                "Contact our customer support team for "
                "questions regarding products, orders, "
                "delivery, payments and returns."
            ),

            (
                "Order Enquiries",
                "Please provide your order number when "
                "requesting assistance. Never share your "
                "UPI PIN, banking password or OTP."
            )

        ]

    },

    "privacy-policy": {

        "title": "Privacy Policy",

        "subtitle": "Information and your privacy.",

        "sections": [

            (
                "Information We Collect",
                "We may collect information necessary to "
                "operate your account and process orders, "
                "including your name, email address, phone "
                "number, delivery address and order details."
            ),

            (
                "How Information Is Used",
                "Information is used for account management, "
                "order processing, delivery, customer support, "
                "fraud prevention and applicable legal obligations."
            ),

            (
                "Payment Information",
                "Payment references and payment status may "
                "be recorded for transaction verification. "
                "Customers must not provide banking passwords, "
                "UPI PINs or OTPs to store representatives."
            ),

            (
                "Cookies and Sessions",
                "The website uses session and security cookies "
                "to support authentication, shopping bags "
                "and essential website functionality. "
                "Optional analytics should be governed by "
                "the applicable consent settings."
            ),

            (
                "Information Sharing",
                "Information necessary to fulfil orders may "
                "be shared with authorized delivery, payment "
                "and technology service providers, or where "
                "disclosure is required by applicable law."
            ),

            (
                "Data Retention",
                "Personal information should be retained only "
                "for legitimate operational purposes and "
                "applicable statutory record-keeping obligations."
            ),

            (
                "Your Rights",
                "Customers may contact the designated support "
                "or grievance contact regarding access, "
                "correction, deletion, consent withdrawal "
                "and other applicable privacy rights."
            ),

            (
                "Security",
                "Appropriate safeguards should be maintained "
                "to protect customer information. No online "
                "system can guarantee absolute security."
            ),

            (
                "Policy Updates",
                "Material changes to this policy should be "
                "communicated as required by applicable law."
            )

        ]

    },

    "terms-and-conditions": {

        "title": "Terms & Conditions",

        "subtitle": "Using Ezy Smart Shop.",

        "sections": [

            (
                "Website Use",
                "Customers must provide accurate information "
                "and use the website for lawful purposes."
            ),

            (
                "Customer Accounts",
                "Customers are responsible for protecting "
                "their account credentials and notifying "
                "support of suspected unauthorized access."
            ),

            (
                "Product Information",
                "Product descriptions, photographs, "
                "measurements, materials and other details "
                "should accurately represent the products sold."
            ),

            (
                "Pricing",
                "Prices are displayed in Indian Rupees. "
                "Applicable charges and the final payable "
                "amount should be disclosed before checkout."
            ),

            (
                "Order Acceptance",
                "Orders are subject to stock availability "
                "and applicable payment verification. "
                "Customers should be informed of any "
                "order rejection or cancellation."
            ),

            (
                "Offers and Discounts",
                "Promotional offers are subject to their "
                "disclosed eligibility, duration and "
                "usage conditions."
            ),

            (
                "Consumer Rights",
                "Nothing in these terms is intended to "
                "exclude or restrict mandatory rights "
                "available under applicable consumer law."
            ),

            (
                "Applicable Law",
                "These terms are governed by applicable "
                "Indian law, without limiting a consumer's "
                "statutory dispute resolution rights."
            )

        ]

    },

    "shipping-policy": {

        "title": "Shipping Policy",

        "subtitle": "From our store to your doorstep.",

        "sections": [

            (
                "Delivery Locations",
                "Delivery availability depends on supported "
                "shipping zones and serviceable addresses."
            ),

            (
                "Shipping Charges",
                "Applicable shipping charges and eligible "
                "free delivery offers are displayed during "
                "the checkout process."
            ),

            (
                "Dispatch and Delivery",
                "Dispatch and estimated delivery periods "
                "depend on product availability, destination "
                "and courier operations."
            ),

            (
                "Order Tracking",
                "Customers can review order status through "
                "their account. Courier tracking information "
                "will be displayed when available."
            ),

            (
                "Delivery Problems",
                "Contact customer support regarding delayed, "
                "missing, damaged or incorrectly delivered orders."
            )

        ]

    },

    "return-refund-policy": {

        "title": "Return & Refund Policy",

        "subtitle": "Clear and fair return procedures.",

        "sections": [

            (
                "Return Eligibility",
                "Return eligibility depends on the disclosed "
                "product-specific conditions and applicable "
                "consumer protection requirements."
            ),

            (
                "Defective or Incorrect Products",
                "Customers receiving defective, damaged, "
                "incorrect, spurious or materially "
                "misdescribed products may contact support "
                "for appropriate remedies under applicable law."
            ),

            (
                "Requesting a Return",
                "Use the available order return option or "
                "contact customer support with the order "
                "number and details of the issue."
            ),

            (
                "Product Inspection",
                "Returned products may be inspected to "
                "establish their condition and verify "
                "the reported issue."
            ),

            (
                "Hygiene-Sensitive Products",
                "Any restrictions on voluntary returns "
                "for hygiene-sensitive products must be "
                "clearly disclosed before purchase and "
                "must not override statutory consumer rights."
            ),

            (
                "Refund Processing",
                "Approved refunds should be processed "
                "through an appropriate payment method "
                "within the disclosed and applicable period."
            ),

            (
                "Refund Status",
                "Contact support if an approved refund "
                "has not been received within the "
                "communicated timeframe."
            )

        ]

    },

    "cancellation-policy": {

        "title": "Cancellation Policy",

        "subtitle": "Managing your orders.",

        "sections": [

            (
                "Customer Cancellation",
                "Customers may request cancellation through "
                "their account where the order status "
                "permits cancellation."
            ),

            (
                "Orders Already Dispatched",
                "For orders already dispatched, customers "
                "should contact support regarding available "
                "cancellation or return options."
            ),

            (
                "Prepaid Orders",
                "Payment status must be verified before "
                "cancelling a prepaid order and processing "
                "any applicable refund."
            ),

            (
                "Store-Initiated Cancellation",
                "Customers should be informed when an "
                "order cannot be fulfilled because of "
                "stock, delivery or other legitimate issues."
            ),

            (
                "Cancellation Charges",
                "Any cancellation charges must comply "
                "with applicable consumer protection rules "
                "and be disclosed before purchase."
            )

        ]

    },

    "payment-policy": {

        "title": "Payment Policy",

        "subtitle": "Transparent payment information.",

        "sections": [

            (
                "Available Payment Methods",
                "Available payment methods are displayed "
                "during checkout and may depend on "
                "the delivery location and store configuration."
            ),

            (
                "UPI Payments",
                "Where manual UPI payment is enabled, "
                "submitted transaction references are "
                "subject to payment verification."
            ),

            (
                "Cash on Delivery",
                "Cash on Delivery is available only "
                "where supported by the store's delivery "
                "and payment configuration."
            ),

            (
                "Failed or Duplicate Payments",
                "Customers should contact support if "
                "money has been debited but an order "
                "does not show the correct payment status."
            ),

            (
                "Payment Safety",
                "Never share your UPI PIN, card PIN, "
                "banking password or OTP with anyone "
                "claiming to represent the store."
            )

        ]

    },

    "grievance-redressal": {

        "title": "Grievance Redressal",

        "subtitle": "Customer concerns and resolution.",

        "sections": [

            (
                "Submitting a Complaint",
                "Customers may submit complaints using "
                "the designated grievance contact and "
                "provide relevant order details."
            ),

            (
                "Acknowledgement",
                "Consumer complaints should be acknowledged "
                "within 48 hours of receipt, in accordance "
                "with applicable e-commerce requirements."
            ),

            (
                "Resolution",
                "Consumer grievances should be addressed "
                "within one month of receipt, subject "
                "to applicable legal requirements."
            ),

            (
                "Escalation",
                "Customers retain the right to approach "
                "appropriate consumer protection authorities "
                "and dispute resolution mechanisms."
            )

        ]

    },

    "faq": {

        "title": "Frequently Asked Questions",

        "subtitle": "Helpful answers for your shopping journey.",

        "sections": [

            (
                "How do I place an order?",
                "Choose a product, select available options, "
                "add it to your shopping bag and complete checkout."
            ),

            (
                "How can I track my order?",
                "Sign in to your account and open your "
                "order details to view its current status."
            ),

            (
                "Is Cash on Delivery available?",
                "COD availability is displayed during checkout "
                "for supported delivery locations."
            ),

            (
                "How can I cancel an order?",
                "Open the order in your account and use "
                "the cancellation option if available."
            ),

            (
                "How do I request a return?",
                "Open your delivered order and use the "
                "available return option or contact support."
            ),

            (
                "How can I contact customer support?",
                "Visit the Contact Us page for the "
                "configured customer support details."
            )

        ]

    }

}

PY

# ========================================
# LEGAL PAGE VIEWS
# ========================================

cat > core/legal_views.py <<'PY'
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_safe

from core.legal_config import (
    business_information,
    missing_business_information
)

from core.legal_content import POLICIES


@require_safe
def legal_page(request, slug):

    policy = POLICIES.get(slug)

    if not policy:

        raise Http404("Policy not found")

    business = business_information()

    draft = (

        not business["policies_approved"]

        or bool(missing_business_information())

    )

    response = render(

        request,

        "legal/policy.html",

        {

            "policy": policy,

            "policy_slug": slug,

            "business": business,

            "policy_draft": draft

        }

    )

    if draft:

        response["X-Robots-Tag"] = "noindex"

    return response


@require_safe
def legal_directory(request):

    return render(

        request,

        "legal/directory.html",

        {

            "policies": POLICIES,

            "business": business_information()

        }

    )

PY

# ========================================
# LEGAL URL CONFIGURATION
# ========================================

cat > core/legal_urls.py <<'PY'
from django.urls import path

from core.legal_views import (
    legal_page,
    legal_directory
)

from core.legal_content import POLICIES


app_name = "legal"

urlpatterns = [

    path(
        "legal/",
        legal_directory,
        name="directory"
    )

]

for slug in POLICIES:

    urlpatterns.append(

        path(

            f"{slug}/",

            legal_page,

            {"slug": slug},

            name=slug

        )

    )

PY

# ========================================
# PROFESSIONAL LEGAL PAGE TEMPLATE
# ========================================

cat > templates/legal/policy.html <<'HTML'
{% extends "base.html" %}
{% load static %}

{% block title %}
{{ policy.title }} | Ezy Smart Shop
{% endblock %}

{% block content %}

<link rel="stylesheet"
      href="{% static 'css/legal-pages.css' %}">

<div class="ezy-container legal-page">

    <nav class="legal-breadcrumb">

        <a href="/">Home</a>
        <span>/</span>

        <a href="{% url 'legal:directory' %}">
            Help & Information
        </a>

    </nav>

    <header class="legal-hero">

        <span>EZY SMART SHOP</span>

        <h1>{{ policy.title }}</h1>

        <p>{{ policy.subtitle }}</p>

    </header>

    {% if policy_draft %}

    <aside class="legal-draft">

        <strong>Draft policy — pending approval</strong>

        <p>
            Business details and policy conditions
            are being finalized. This draft is not
            the approved commercial policy.
        </p>

    </aside>

    {% endif %}

    {% if business.effective_date %}

    <p class="legal-date">
        Effective date: {{ business.effective_date }}
    </p>

    {% endif %}

    <article class="legal-article">

        {% for heading, paragraph in policy.sections %}

        <section>

            <h2>{{ heading }}</h2>

            <p>{{ paragraph }}</p>

        </section>

        {% endfor %}

        {% if policy_slug == "shipping-policy" %}

            {% if business.dispatch_days %}

            <section>

                <h2>Dispatch Time</h2>

                <p>{{ business.dispatch_days }}</p>

            </section>

            {% endif %}

        {% endif %}

        {% if policy_slug == "return-refund-policy" %}

            {% if business.return_days %}

            <section>

                <h2>Return Request Period</h2>

                <p>{{ business.return_days }}</p>

            </section>

            {% endif %}

            {% if business.refund_days %}

            <section>

                <h2>Refund Processing Period</h2>

                <p>{{ business.refund_days }}</p>

            </section>

            {% endif %}

        {% endif %}

        <section class="legal-business">

            <h2>Business Information</h2>

            <p>
                {{ business.store_name }}
            </p>

            {% if business.legal_name %}
            <p>{{ business.legal_name }}</p>
            {% endif %}

            {% if business.business_address %}
            <p>{{ business.business_address|linebreaksbr }}</p>
            {% endif %}

            {% if business.support_email %}
            <p>Email: {{ business.support_email }}</p>
            {% endif %}

            {% if business.support_phone %}
            <p>Phone: {{ business.support_phone }}</p>
            {% endif %}

            {% if business.support_hours %}
            <p>Support hours: {{ business.support_hours }}</p>
            {% endif %}

            {% if business.gstin %}
            <p>GSTIN: {{ business.gstin }}</p>
            {% endif %}

            {% if policy_slug == "grievance-redressal" %}

                {% if business.grievance_officer %}
                <p>
                    Grievance officer:
                    {{ business.grievance_officer }}
                </p>
                {% endif %}

                {% if business.grievance_email %}
                <p>{{ business.grievance_email }}</p>
                {% endif %}

                {% if business.grievance_phone %}
                <p>{{ business.grievance_phone }}</p>
                {% endif %}

            {% endif %}

        </section>

    </article>

    <a class="legal-back"
       href="{% url 'legal:directory' %}">

        All Help & Information

    </a>

</div>

{% endblock %}
HTML

cat > templates/legal/directory.html <<'HTML'
{% extends "base.html" %}
{% load static %}

{% block title %}
Help & Information | Ezy Smart Shop
{% endblock %}

{% block content %}

<link rel="stylesheet"
      href="{% static 'css/legal-pages.css' %}">

<div class="ezy-container legal-page">

    <header class="legal-hero">

        <span>CUSTOMER CARE</span>

        <h1>Help & Information</h1>

        <p lang="ar" dir="rtl">نحن هنا لمساعدتك</p>

        <p>
            Everything you need to know about
            shopping with Ezy Smart Shop.
        </p>

    </header>

    <div class="legal-directory">

        {% for slug, policy in policies.items %}

        <a href="{% url 'legal:'|add:slug %}">

            <strong>{{ policy.title }}</strong>

            <small>{{ policy.subtitle }}</small>

            <span aria-hidden="true">→</span>

        </a>

        {% endfor %}

    </div>

</div>

{% endblock %}
HTML

# ========================================
# STOREFRONT LEGAL FOOTER
# ========================================

cat > templates/legal/footer.html <<'HTML'
<section class="ezy-legal-footer"
         aria-label="Customer information">

    <div class="ezy-container">

        <div class="legal-footer-brand">

            <strong>EZY SMART SHOP</strong>

            <p>Style. Simplicity. Everyday elegance.</p>

        </div>

        <div class="legal-footer-links">

            <a href="{% url 'legal:about-us' %}">
                About Us
            </a>

            <a href="{% url 'legal:contact-us' %}">
                Contact Us
            </a>

            <a href="{% url 'legal:faq' %}">
                FAQs
            </a>

            <a href="{% url 'legal:privacy-policy' %}">
                Privacy
            </a>

            <a href="{% url 'legal:terms-and-conditions' %}">
                Terms
            </a>

            <a href="{% url 'legal:shipping-policy' %}">
                Shipping
            </a>

            <a href="{% url 'legal:return-refund-policy' %}">
                Returns & Refunds
            </a>

            <a href="{% url 'legal:cancellation-policy' %}">
                Cancellation
            </a>

            <a href="{% url 'legal:payment-policy' %}">
                Payments
            </a>

            <a href="{% url 'legal:grievance-redressal' %}">
                Grievance Redressal
            </a>

        </div>

        <p class="legal-copyright">

            © {% now "Y" %} Ezy Smart Shop.

        </p>

    </div>

</section>
HTML

# ========================================
# MODERN CHAMPAGNE DESIGN
# ========================================

cat > static/css/legal-pages.css <<'CSS'

.legal-page {
    padding-top: 20px;
    padding-bottom: 35px;
    max-width: 950px;
    margin-inline: auto;
    color: #171717;
}

.legal-breadcrumb {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 12px;
    margin-bottom: 15px;
}

.legal-breadcrumb a {
    color: #74634F;
}

.legal-hero {
    padding: 32px 24px;
    border-radius: 16px;
    background: linear-gradient(
        135deg,#EADDD0,#FAF6F1
    );
}

.legal-hero > span {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #796047;
}

.legal-hero h1 {
    font-family: Georgia,serif;
    font-size: clamp(28px,6vw,46px);
    font-weight: 400;
    margin: 12px 0;
}

.legal-hero p {
    font-size: 13px;
    line-height: 1.7;
}

.legal-hero p[lang="ar"] {
    text-align: left;
    color: #796047;
}

.legal-draft {
    margin-top: 18px;
    padding: 15px;
    border: 1px solid #D6B87C;
    border-radius: 10px;
    background: #FFF8E8;
    color: #674A17;
    font-size: 13px;
    line-height: 1.7;
}

.legal-date {
    font-size: 12px;
    color: #746B62;
    margin: 18px 0;
}

.legal-article {
    background: #FFFFFF;
    border: 1px solid #EAE3DD;
    border-radius: 14px;
    padding: 24px;
    margin-top: 18px;
}

.legal-article section {
    margin-bottom: 26px;
}

.legal-article section:last-child {
    margin-bottom: 0;
}

.legal-article h2 {
    font-size: 17px;
    margin-bottom: 10px;
}

.legal-article p {
    font-size: 14px;
    line-height: 1.85;
    color: #4B4540;
    overflow-wrap: anywhere;
}

.legal-business {
    border-top: 1px solid #EAE3DD;
    padding-top: 22px;
}

.legal-back {
    display: inline-flex;
    align-items: center;
    min-height: 44px;
    padding: 12px 20px;
    background: #171717;
    color: #FFFFFF;
    border-radius: 8px;
    margin-top: 18px;
    text-decoration: none;
    font-size: 13px;
}

.legal-directory {
    display: grid;
    grid-template-columns:
        repeat(2,minmax(0,1fr));
    gap: 12px;
    margin-top: 22px;
}

.legal-directory a {
    position: relative;
    padding: 20px 40px 20px 16px;
    border: 1px solid #EAE3DD;
    border-radius: 12px;
    background: #FFFFFF;
    color: #171717;
    text-decoration: none;
}

.legal-directory strong {
    display: block;
    font-size: 15px;
}

.legal-directory small {
    display: block;
    font-size: 12px;
    color: #746B62;
    line-height: 1.6;
    margin-top: 7px;
}

.legal-directory a > span {
    position: absolute;
    right: 15px;
    top: 22px;
    color: #796047;
}

.ezy-legal-footer {
    background: #171717;
    color: #FFFFFF;
    padding: 28px 16px;
    margin-top: 30px;
}

.legal-footer-brand strong {
    font-size: 15px;
    letter-spacing: 2px;
}

.legal-footer-brand p {
    font-size: 12px;
    color: #D7C7B5;
    line-height: 1.7;
}

.legal-footer-links {
    display: grid;
    grid-template-columns:
        repeat(3,minmax(0,1fr));
    gap: 8px 16px;
    margin-top: 20px;
}

.legal-footer-links a {
    display: flex;
    align-items: center;
    min-height: 36px;
    font-size: 12px;
    color: #F4EEE8;
    text-decoration: none;
}

.legal-copyright {
    border-top: 1px solid #FFFFFF20;
    margin-top: 22px;
    padding-top: 18px;
    font-size: 11px;
    color: #D7C7B5;
}

@media(max-width:767px) {

    .legal-page {
        padding-top: 12px;
    }

    .legal-hero {
        padding: 24px 18px;
    }

    .legal-article {
        padding: 18px;
    }

    .legal-directory {
        grid-template-columns: 1fr;
    }

    .legal-footer-links {
        grid-template-columns:
            repeat(2,minmax(0,1fr));
    }

}

CSS

# ========================================
# BUSINESS CONFIGURATION TEMPLATE
# ========================================

if [ ! -f docs/legal/business-details.env.example ]; then

cat > docs/legal/business-details.env.example <<'ENV'

EZY_LEGAL_NAME=""
EZY_BUSINESS_ADDRESS=""
EZY_SUPPORT_EMAIL=""
EZY_SUPPORT_PHONE=""

EZY_GRIEVANCE_OFFICER=""
EZY_GRIEVANCE_EMAIL=""
EZY_GRIEVANCE_PHONE=""

EZY_GSTIN=""

EZY_RETURN_DAYS=""
EZY_REFUND_DAYS=""
EZY_DISPATCH_DAYS=""
EZY_SUPPORT_HOURS=""

EZY_POLICY_EFFECTIVE_DATE=""

EZY_POLICIES_APPROVED=no

ENV

fi

# ========================================
# LEGAL READINESS COMMAND
# ========================================

cat > core/management/commands/audit_legal.py <<'PY'
from django.core.management.base import (
    BaseCommand,
    CommandError
)

from core.legal_config import (
    business_information,
    missing_business_information
)


class Command(BaseCommand):

    help = "Review business information and policy readiness."

    def add_arguments(self, parser):

        parser.add_argument(
            "--strict",
            action="store_true"
        )

    def handle(self, *args, **options):

        business = business_information()

        missing = missing_business_information()

        self.stdout.write(
            "\nEZY SMART SHOP — LEGAL READINESS"
        )

        self.stdout.write("=" * 45)

        for field in missing:

            self.stdout.write(

                self.style.WARNING(
                    f"[MISSING] {field}"
                )

            )

        approved = business["policies_approved"]

        self.stdout.write(
            f"\nMissing business fields: {len(missing)}"
        )

        self.stdout.write(
            f"Manual policy approval: {approved}"
        )

        if missing or not approved:

            self.stdout.write(

                self.style.WARNING(
                    "LEGAL POLICIES REMAIN IN DRAFT MODE"
                )

            )

            if options["strict"]:

                raise CommandError(
                    "Legal readiness requirements incomplete."
                )

        else:

            self.stdout.write(

                self.style.SUCCESS(
                    "Business configuration checks passed."
                )

            )

        self.stdout.write(
            "This check is not a legal compliance certification."
        )

PY

# ========================================
# ACTIVATE LEGAL PAGES
# ========================================

rollback() {

    echo "Verification failed. Restoring active configuration."

    cp "$BACKUP/config/urls.py" config/urls.py

    cp "$BACKUP/templates/base.html" templates/base.html

    if [ -f "$BACKUP/core/test_legal_pages.py" ]; then

        cp "$BACKUP/core/test_legal_pages.py" \
           core/test_legal_pages.py

    else

        rm -f core/test_legal_pages.py

    fi

    echo "Backup retained: $BACKUP"

}

trap 'rollback' ERR

python - <<'PY'
from pathlib import Path
import hashlib

urls = Path("config/urls.py")

source = urls.read_text()

marker = "# EZY LEGAL INFORMATION ROUTES"

if marker not in source:

    source += """

# EZY LEGAL INFORMATION ROUTES

from django.urls import include, path

urlpatterns += [

    path("", include("core.legal_urls"))

]

"""

    compile(source,str(urls),"exec")

    urls.write_text(source)

base = Path("templates/base.html")

source = base.read_text()

if "</head>" not in source or "</body>" not in source:

    raise SystemExit(
        "Base template structure not recognized."
    )

version = hashlib.sha256(

    Path(
        "static/css/legal-pages.css"
    ).read_bytes()

).hexdigest()[:12]

if "css/legal-pages.css" not in source:

    stylesheet = (

        '<link rel="stylesheet" href="'
        "{% static 'css/legal-pages.css' %}"
        f'?v={version}">\n'

    )

    source = source.replace(

        "</head>",

        stylesheet + "</head>",

        1

    )

footer = '{% include "legal/footer.html" %}'

if footer not in source:

    source = source.replace(

        "</body>",

        footer + "\n</body>",

        1

    )

base.write_text(source)

print("Legal routes activated.")
print("Legal footer connected.")

PY

# Remove duplicate stylesheet references
# from the individual legal templates.

python - <<'PY'
from pathlib import Path
import re

for filename in ("policy.html","directory.html"):

    path = Path("templates/legal") / filename

    source = path.read_text()

    source = re.sub(

        r'<link\b[^>]*legal-pages\.css[^>]*>',

        "",

        source,

        flags=re.S

    )

    path.write_text(source)

PY

# ========================================
# AUTOMATED TESTS
# ========================================

cat > core/test_legal_pages.py <<'PY'
from django.test import TestCase
from django.urls import reverse

from unittest.mock import patch

from core.legal_content import POLICIES
from core.legal_config import business_information


class LegalPageTests(TestCase):

    def test_all_policy_pages_available(self):

        for slug in POLICIES:

            with self.subTest(policy=slug):

                response = self.client.get(
                    reverse(f"legal:{slug}")
                )

                self.assertEqual(
                    response.status_code,200
                )

    def test_legal_directory_available(self):

        response = self.client.get(
            reverse("legal:directory")
        )

        self.assertContains(
            response,"Help &amp; Information"
        )

    def test_privacy_policy_content(self):

        response = self.client.get(
            reverse("legal:privacy-policy")
        )

        self.assertContains(
            response,"Privacy Policy"
        )

    def test_footer_available(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            reverse("legal:privacy-policy")
        )

    def test_policy_draft_warning(self):

        business = business_information()

        business["policies_approved"] = False

        with patch(
            "core.legal_views.business_information",
            return_value=business
        ):

            response = self.client.get(
                reverse("legal:privacy-policy")
            )

        self.assertContains(
            response,"Draft policy"
        )

        self.assertEqual(
            response["X-Robots-Tag"],
            "noindex"
        )

    def test_policy_post_not_allowed(self):

        response = self.client.post(
            reverse("legal:privacy-policy")
        )

        self.assertEqual(
            response.status_code,405
        )

    def test_grievance_page_available(self):

        response = self.client.get(
            reverse("legal:grievance-redressal")
        )

        self.assertContains(
            response,"48 hours"
        )

    def test_payment_safety_information(self):

        response = self.client.get(
            reverse("legal:payment-policy")
        )

        self.assertContains(
            response,"UPI PIN"
        )

PY

python manage.py check

python manage.py test core.test_legal_pages

python manage.py test

python manage.py collectstatic --noinput

trap - ERR

echo ""
echo "Running legal readiness review..."

python manage.py audit_legal

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " LEGAL PAGES INSTALLED"
echo "========================================"

echo ""
echo "Legal information centre: /legal/"
echo "Business configuration:"
echo "docs/legal/business-details.env.example"
echo ""
echo "Backup: $BACKUP"
echo ""
echo "Policy status: DRAFT UNTIL APPROVED"
echo "No database migrations applied."
echo "No additional server started."

