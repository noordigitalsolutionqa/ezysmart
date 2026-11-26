#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/collections-repair-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r core config templates static "$BACKUP/"

echo "Backup: $BACKUP"

mkdir -p templates/core
mkdir -p static/css

cat > core/collection_directory.py <<'PY'
from django.db.models import Count, Q
from django.shortcuts import render

from products.models import Category


def collection_directory(request):

    categories = Category.objects.filter(

        is_active=True

    ).annotate(

        available_products=Count(

            "products",

            filter=Q(
                products__is_active=True
            ),

            distinct=True

        )

    ).filter(

        available_products__gt=0

    ).order_by("name")

    return render(

        request,

        "core/collection_directory.html",

        {
            "collections": categories
        }

    )

PY

cat > templates/core/collection_directory.html <<'HTML'
{% extends "base.html" %}
{% load static %}

{% block title %}
Collections | Ezy Smart Shop
{% endblock %}

{% block content %}

<link rel="stylesheet"
      href="{% static 'css/collection-directory.css' %}">

<main class="ezy-container collection-directory">

    <section class="collection-intro">

        <span>THE EZY STYLE EDIT</span>

        <h1>Discover Your Style.</h1>

        <p lang="ar" dir="rtl">
            اكتشفي أناقتك
        </p>

        <p>
            Explore our collections and find
            your everyday favourites.
        </p>

    </section>

    <div class="collection-heading">

        <h2>Shop by Category</h2>

        <a href="{% url 'products:list' %}">
            All Products
        </a>

    </div>

    <div class="collection-grid">

        {% for category in collections %}

        <a class="collection-card"
           href="{% url 'products:list' %}?category={{ category.slug|urlencode }}">

            <div class="collection-photo">

                <img
                    src="{% static 'images/product-placeholder.svg' %}"
                    alt=""
                    loading="lazy"
                    decoding="async">

            </div>

            <div class="collection-info">

                <h3>{{ category.name }}</h3>

                <span>
                    {{ category.available_products }}
                    product{{ category.available_products|pluralize }}
                </span>

                <strong>
                    Explore →
                </strong>

            </div>

        </a>

        {% empty %}

        <p>New collections are coming soon.</p>

        {% endfor %}

    </div>

</main>

{% endblock %}
HTML

cat > static/css/collection-directory.css <<'CSS'

.collection-directory {
    padding-top: 16px;
    padding-bottom: 30px;
}

.collection-intro {
    background: linear-gradient(
        135deg,#EADDD0,#FAF6F1
    );
    border-radius: 16px;
    padding: 32px 22px;
    color: #171717;
}

.collection-intro > span {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #796047;
}

.collection-intro h1 {
    font-family: Georgia,serif;
    font-size: clamp(30px,6vw,52px);
    font-weight: 400;
    margin: 12px 0;
}

.collection-intro p {
    font-size: 13px;
    line-height: 1.6;
}

.collection-intro p[lang="ar"] {
    font-size: 17px;
    text-align: left;
    color: #796047;
}

.collection-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin: 26px 0 14px;
}

.collection-heading h2 {
    font-size: 19px;
}

.collection-heading a {
    font-size: 12px;
    color: #171717;
}

.collection-grid {
    display: grid;
    grid-template-columns:
        repeat(4,minmax(0,1fr));
    gap: 16px;
}

.collection-card {
    display: block;
    min-width: 0;
    background: #FFFFFF;
    color: #171717;
    border: 1px solid #EAE3DD;
    border-radius: 12px;
    overflow: hidden;
    text-decoration: none;
}

.collection-photo {
    aspect-ratio: 4/3;
    background: #F4EEE8;
}

.collection-photo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    padding: 15px;
}

.collection-info {
    padding: 14px;
}

.collection-info h3 {
    font-size: 15px;
    margin: 0 0 6px;
    overflow-wrap: anywhere;
}

.collection-info span {
    display: block;
    color: #746B62;
    font-size: 12px;
}

.collection-info strong {
    display: block;
    font-size: 12px;
    margin-top: 14px;
    color: #796047;
}

@media(max-width:767px) {

    .collection-grid {
        grid-template-columns:
            repeat(2,minmax(0,1fr));
        gap: 10px;
    }

    .collection-info {
        padding: 12px;
    }

    .collection-info h3 {
        font-size: 13px;
    }

}

CSS

rollback() {

    echo "Verification failed. Restoring URL configuration."

    cp "$BACKUP/config/urls.py" config/urls.py

    if [ -f "$BACKUP/core/test_collection_directory.py" ]; then

        cp "$BACKUP/core/test_collection_directory.py" \
           core/test_collection_directory.py

    else

        rm -f core/test_collection_directory.py

    fi

}

trap 'rollback' ERR

python - <<'PY'
import os
from pathlib import Path

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from django.urls import reverse, NoReverseMatch

try:

    print(
        "Existing collections route:",
        reverse("collection_directory")
    )

except NoReverseMatch:

    path = Path("config/urls.py")

    source = path.read_text()

    source += """

# EZY COLLECTION DIRECTORY

from django.urls import path
from core.collection_directory import collection_directory

urlpatterns += [

    path(
        "collections/",
        collection_directory,
        name="collection_directory"
    )

]

"""

    compile(source,str(path),"exec")

    path.write_text(source)

    print("Collections route registered.")

PY

cat > core/test_collection_directory.py <<'PY'
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product


class CollectionDirectoryTests(TestCase):

    def test_directory_available(self):

        response = self.client.get(
            reverse("collection_directory")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_active_collection_visible(self):

        category = Category.objects.create(
            name="Test Collection",
            slug="test-collection",
            is_active=True
        )

        Product.objects.create(
            name="Collection Product",
            slug="collection-product",
            sku="COLLECTION-TEST-001",
            category=category,
            price=299,
            stock=5,
            is_active=True
        )

        response = self.client.get(
            reverse("collection_directory")
        )

        self.assertContains(
            response,
            "Test Collection"
        )

    def test_empty_category_hidden(self):

        Category.objects.create(
            name="Empty Test Category",
            slug="empty-test-category",
            is_active=True
        )

        response = self.client.get(
            reverse("collection_directory")
        )

        self.assertNotContains(
            response,
            "Empty Test Category"
        )

PY

python manage.py check

python manage.py test core.test_collection_directory

python manage.py test

python manage.py collectstatic --noinput

trap - ERR

echo ""
echo "========================================"
echo " COLLECTIONS DIRECTORY VERIFIED"
echo "========================================"
echo ""
echo "Page: /collections/"
echo "Backup: $BACKUP"
echo ""

python scripts/audit_storefront.py

echo ""
echo "DEPLOYMENT SECURITY REVIEW"

DEPLOY_STATUS=0

python manage.py check --deploy \
    > docs/storefront-audit/deployment_review.txt 2>&1 \
    || DEPLOY_STATUS=$?

cat docs/storefront-audit/deployment_review.txt

echo ""
echo "Deployment check exit status: $DEPLOY_STATUS"
echo "Review deployment warnings before launch."
echo ""
echo "No additional server started."

