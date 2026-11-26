#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/dubai-refinement-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static "$BACKUP/"

echo "Backup saved: $BACKUP"

cat > static/css/dubai-refinement.css <<'CSS'

:root {
    --primary: #171717;
    --primary-dark: #080808;
    --primary-light: #F1E8DF;
    --background: #FCFBF9;
    --surface: #FFFFFF;
    --text: #171717;
    --muted: #746E68;
    --border: #EBE5DF;
    --gold: #B89B78;
    --rose-gold: #B89B78;
}

html {
    scroll-behavior: smooth;
}

body {
    margin: 0;
    background: #FCFBF9;
    color: #171717;
    font-family: Arial, Helvetica, sans-serif;
}

button,
input,
select,
textarea {
    font-family: inherit;
}

button,
a,
input {
    -webkit-tap-highlight-color: transparent;
}

/* Announcement bar */

.announcement-bar,
.top-bar,
.ezy-announcement {
    background: #171717;
    color: #F3E5D5;
    font-size: 10px;
    letter-spacing: 1.8px;
    text-align: center;
    padding: 9px 12px;
}

/* Premium header */

.ezy-header {
    background: #FFFFFF;
    border-bottom: 1px solid #EBE5DF;
    box-shadow: none;
}

.ezy-header-inner {
    min-height: 60px;
    padding-block: 6px;
}

.ezy-brand {
    text-decoration: none;
    color: #171717;
    letter-spacing: 1px;
}

.ezy-brand strong {
    font-size: 19px;
    font-weight: 800;
    letter-spacing: -.7px;
}

.ezy-brand small {
    font-size: 8px;
    letter-spacing: 2px;
    color: #746E68;
}

.ezy-brand span {
    color: #171717;
}

.ezy-icon-button {
    background: transparent;
    color: #171717;
    border: none;
    width: 40px;
    height: 40px;
}

/* Search */

.ezy-search {
    margin: 12px 0 16px;
}

.ezy-search-field {
    background: #F4F1EE;
    border: 1px solid #EBE5DF;
    border-radius: 10px;
    min-height: 46px;
}

.ezy-search-field input {
    background: transparent;
    border: none;
    outline: none;
    font-size: 13px;
    color: #171717;
}

.ezy-filter-button {
    background: #171717;
    color: #FFFFFF;
    border-radius: 10px;
}

/* Luxury promotional banner */

.ezy-hero {
    background: linear-gradient(
        120deg,
        #E7D4C3,
        #F4EBE3
    ) !important;
    border-radius: 14px;
    border: none;
    min-height: 220px;
    padding: 24px;
    box-shadow: none;
}

.ezy-hero-content {
    max-width: 100%;
}

.ezy-hero h1,
.ezy-hero h2 {
    font-family: Georgia, serif;
    font-weight: 400;
    letter-spacing: -1.5px;
    line-height: 1.08;
    color: #171717;
}

.ezy-hero p {
    color: #65584C;
    font-size: 13px;
}

.ezy-hero .ezy-button {
    background: #171717;
    color: #FFFFFF;
    border-radius: 7px;
    padding: 12px 20px;
    font-size: 12px;
    letter-spacing: .5px;
}

/* Categories */

.ezy-categories,
.ezy-visual-categories {
    gap: 14px;
    padding-block: 8px 12px;
}

.ezy-category,
.ezy-visual-category {
    flex: 0 0 74px;
    text-decoration: none;
    color: #171717;
}

.ezy-category-icon,
.ezy-category-photo {
    width: 66px;
    height: 66px;
    border-radius: 50%;
    background: #F0E5DD;
    border: 1px solid #E8D9CB;
    box-shadow: none;
}

.ezy-category-icon svg,
.ezy-category-photo svg {
    color: #8B735D;
    width: 26px;
    height: 26px;
}

.ezy-category span,
.ezy-visual-category span {
    font-size: 11px;
    font-weight: 600;
    line-height: 1.4;
}

/* Section headings */

.ezy-section {
    margin-block: 24px;
}

.ezy-section-heading h2 {
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -.6px;
    color: #171717;
}

.ezy-section-heading a {
    font-size: 11px;
    font-weight: 600;
    color: #74604A;
}

/* Product cards */

.ezy-grid {
    gap: 12px;
}

.ezy-product-card {
    background: #FFFFFF;
    border: 1px solid #F0EBE6;
    border-radius: 10px;
    box-shadow: none;
    overflow: hidden;
}

.ezy-product-photo {
    aspect-ratio: 4 / 5;
    background: #F1ECE7;
    overflow: hidden;
}

.ezy-product-photo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
}

.ezy-product-info {
    padding: 11px;
}

.ezy-product-name {
    font-size: 13px;
    line-height: 1.45;
    font-weight: 600;
    color: #171717;
    min-height: 38px;
}

.ezy-product-price {
    font-size: 16px;
    font-weight: 700;
    color: #171717;
}

.ezy-product-mrp {
    color: #817A73;
    font-size: 11px;
}

.ezy-product-badge {
    background: #171717;
    color: #FFFFFF;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 600;
}

.ezy-wishlist-button {
    background: #FFFFFF;
    color: #171717;
    border-radius: 50%;
    box-shadow: none;
}

.ezy-quick-add {
    width: 36px;
    height: 36px;
    background: #171717;
    color: #FFFFFF;
    border-radius: 50%;
}

.ezy-stock {
    color: #387056;
    font-size: 11px;
}

/* Buttons */

.ezy-button {
    background: #171717;
    color: #FFFFFF;
    border-radius: 8px;
}

.ezy-button:hover {
    background: #333333;
}

/* Bottom navigation */

.ezy-bottom-nav {
    background: #FFFFFF;
    border-top: 1px solid #EBE5DF;
    box-shadow: none;
}

.ezy-nav-item {
    color: #746E68;
    font-size: 10px;
}

.ezy-nav-item.active {
    color: #171717;
    font-weight: 700;
}

.ezy-nav-item.active .ezy-nav-icon {
    background: #F0E5DD;
    color: #171717;
}

/* Panels and forms */

.ezy-panel {
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 12px;
    box-shadow: none;
}

.ezy-form input,
.ezy-form select,
.ezy-form textarea {
    border: 1px solid #DDD6CE;
    border-radius: 8px;
    background: #FFFFFF;
    color: #171717;
}

:focus-visible {
    outline: 2px solid #8B735D;
    outline-offset: 3px;
}

/* Mobile layout */

@media(max-width:767px) {

    .ezy-container {
        padding-inline: 12px;
    }

    .ezy-header-inner {
        min-height: 54px;
    }

    .ezy-brand strong {
        font-size: 17px;
    }

    .ezy-hero {
        min-height: 180px;
        padding: 20px;
    }

    .ezy-hero h1,
    .ezy-hero h2 {
        font-size: 32px;
    }

    .ezy-grid {
        grid-template-columns:
            repeat(2,minmax(0,1fr));
        gap: 10px;
    }

    .ezy-category-icon,
    .ezy-category-photo {
        width: 62px;
        height: 62px;
    }

    .ezy-section-heading h2 {
        font-size: 19px;
    }

    .ezy-product-info {
        padding: 9px;
    }

    .ezy-product-name {
        font-size: 12px;
    }

    .ezy-product-price {
        font-size: 15px;
    }

    .ezy-sticky-purchase {
        bottom: calc(
            72px + env(safe-area-inset-bottom)
        );
    }
}

@media(prefers-reduced-motion:reduce) {

    html {
        scroll-behavior: auto;
    }

}

CSS

python - <<'PY'
from pathlib import Path
import hashlib
import re

base = Path("templates/base.html")
css = Path("static/css/dubai-refinement.css")

text = base.read_text()

if "</head>" not in text:
    raise SystemExit("Base template head missing.")

assistant = Path("static/css/assistant.css")

if assistant.exists():

    candidates = []

    for selector, rules in re.findall(
        r"([^{}]+)\{([^{}]+)\}",
        assistant.read_text()
    ):

        selector = selector.strip()

        if (
            re.fullmatch(r"[.#][\w-]+", selector)
            and re.search(
                r"launcher|toggle|fab|trigger",
                selector,
                re.I
            )
            and re.search(
                r"position\s*:\s*fixed",
                rules
            )
        ):
            candidates.append(selector)

    candidates = sorted(set(candidates))

    if len(candidates) == 1:

        selector = candidates[0]

        with css.open("a") as output:

            output.write(f"""

{selector} {{
    background: #171717 !important;
    color: #FFFFFF !important;
}}

@media(max-width:767px) {{
    {selector} {{
        bottom: calc(
            150px + env(safe-area-inset-bottom)
        ) !important;
        right: 14px !important;
        width: 44px !important;
        height: 44px !important;
    }}
}}

""")

        print("Assistant updated:", selector)

    else:

        print(
            "Assistant selector requires inspection."
        )

version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

text = re.sub(
    r'<link\b[^>]*dubai-refinement\.css[^>]*>',
    "",
    text,
    flags=re.I | re.S
)

link = (
    '<link rel="stylesheet" href="'
    "{% static 'css/dubai-refinement.css' %}"
    f'?v={version}">'
)

text = text.replace(
    "</head>",
    link + "\n</head>",
    1
)

base.write_text(text)

print("Luxury refinement activated.")
print("CSS cache version:", version)

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py shell <<'PY'
from django.test import Client

client = Client(HTTP_HOST="localhost")

for url in [
    "/",
    "/shop/",
    "/search/",
    "/cart/"
]:

    response = client.get(url)

    assert response.status_code == 200, url

    assert (
        b"dubai-refinement.css?v="
        in response.content
    ), url

    print("PASS:", url)

print("Storefront verification completed.")

PY

python manage.py test

echo ""
echo "======================================"
echo " EZY SMART SHOP"
echo " DUBAI STOREFRONT REFINEMENT"
echo " INSTALLATION COMPLETED"
echo "======================================"
echo ""
echo "Open http://127.0.0.1:8011/"
echo ""

python manage.py runserver 127.0.0.1:8011 --noreload

