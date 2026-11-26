#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"

source venv/bin/activate

echo "Installing EZY Modern Dubai Boutique..."

BACKUP="backups/dubai-theme-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"

cp -r templates static "$BACKUP/"

echo "Backup created: $BACKUP"

mkdir -p static/css

cat > static/css/dubai-modern.css <<'CSS'

:root {
    --primary: #171717;
    --primary-dark: #000000;
    --primary-light: #F0E5DD;
    --rose-gold: #B89B78;
    --background: #FCFBF9;
    --surface: #FFFFFF;
    --text: #171717;
    --muted: #85817D;
    --border: #EEEAE5;
    --gold: #B89B78;
    --dubai-nude: #F0E5DD;
    --dubai-black: #171717;
    --dubai-gold: #B89B78;
}

* {
    -webkit-tap-highlight-color: transparent;
}

body {
    background: #FCFBF9;
    color: #171717;
    font-family: Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
}

.ezy-container {
    max-width: 1280px;
    padding-inline: 18px;
    margin-inline: auto;
}

.ezy-header {
    background: #FFFFFF;
    border-bottom: 1px solid #EEEAE5;
    box-shadow: none;
}

.ezy-header-inner {
    min-height: 62px;
    gap: 10px;
}

.ezy-brand {
    color: #171717;
    letter-spacing: -0.8px;
}

.ezy-brand strong,
.ezy-brand span {
    color: #171717;
}

.ezy-icon-button {
    width: 38px;
    height: 38px;
    background: transparent;
    color: #171717;
    border: 0;
    border-radius: 50%;
}

.ezy-icon-button svg {
    width: 22px;
    height: 22px;
}

.ezy-search {
    margin: 12px 0;
}

.ezy-search-field {
    background: #F5F3F0;
    border: 1px solid #EEEAE5;
    border-radius: 12px;
    min-height: 44px;
}

.ezy-search input {
    font-size: 14px;
    min-width: 0;
}

.ezy-filter-button {
    background: #171717;
    color: #FFFFFF;
    border-radius: 12px;
    width: 44px;
    height: 44px;
}

.ezy-hero {
    position: relative;
    background: linear-gradient(
        120deg,
        #E8D7C7,
        #F5EBE3
    ) !important;
    border: 0;
    border-radius: 16px;
    min-height: 210px;
    overflow: hidden;
    padding: 25px;
    color: #171717;
}

.ezy-hero-content {
    position: relative;
    z-index: 2;
}

.ezy-hero h1,
.ezy-hero h2 {
    font-family: Georgia, serif;
    font-size: clamp(30px, 5vw, 48px);
    font-weight: 400;
    line-height: 1.05;
    letter-spacing: -1px;
    color: #171717;
}

.ezy-hero p {
    font-size: 13px;
    line-height: 1.5;
    color: #6C5C50;
}

.ezy-hero .ezy-button,
.ezy-button {
    background: #171717;
    color: #FFFFFF;
    border-radius: 8px;
    border: 0;
}

.ezy-fashion-hero {
    border: 0;
    border-radius: 16px;
    overflow: hidden;
}

.ezy-fashion-slide {
    aspect-ratio: 16 / 8;
}

.ezy-fashion-overlay {
    background: linear-gradient(
        90deg,
        rgba(0,0,0,.65),
        rgba(0,0,0,.12),
        transparent
    );
}

.ezy-fashion-overlay h2 {
    font-family: Georgia, serif;
    font-weight: 400;
}

.ezy-fashion-overlay a {
    background: #FFFFFF;
    color: #171717;
    border-radius: 8px;
}

.ezy-section {
    margin-block: 22px;
}

.ezy-section-heading {
    margin-bottom: 14px;
}

.ezy-section-heading h2 {
    font-family: Arial, sans-serif;
    font-size: 22px;
    font-weight: 650;
    letter-spacing: -0.7px;
    color: #171717;
}

.ezy-section-heading h2::after {
    display: none;
}

.ezy-section-heading a {
    color: #171717;
    font-size: 12px;
    font-weight: 600;
}

.ezy-categories,
.ezy-visual-categories {
    display: flex;
    gap: 14px;
    overflow-x: auto;
    padding: 6px 0 14px;
    scrollbar-width: none;
}

.ezy-category,
.ezy-visual-category {
    flex: 0 0 72px;
    text-align: center;
    font-size: 11px;
}

.ezy-category-icon,
.ezy-category-photo {
    width: 66px;
    height: 66px;
    border-radius: 50%;
    border: 1px solid #E9DFD6;
    background: #F0E5DD;
    box-shadow: none;
    overflow: hidden;
    margin-inline: auto;
}

.ezy-category-icon svg,
.ezy-category-photo svg {
    color: #8B735D;
    width: 25px;
    height: 25px;
}

.ezy-category-icon img,
.ezy-category-photo img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 50%;
}

.ezy-grid {
    gap: 14px;
}

.ezy-product-card {
    background: #FFFFFF;
    border: 0;
    border-radius: 10px;
    box-shadow: none;
    overflow: hidden;
    position: relative;
    min-width: 0;
}

.ezy-product-photo {
    display: block;
    aspect-ratio: 4 / 5;
    background: #F3EFEB;
    overflow: hidden;
}

.ezy-product-photo img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.ezy-product-photo img.ezy-fallback-image {
    object-fit: contain;
}

.ezy-product-info {
    padding: 10px;
}

.ezy-product-name {
    color: #171717;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.4;
}

.ezy-product-price {
    color: #171717;
    font-size: 16px;
    font-weight: 700;
}

.ezy-product-mrp {
    color: #99918B;
    font-size: 11px;
}

.ezy-product-badge {
    background: #171717;
    color: #FFFFFF;
    border-radius: 5px;
    font-size: 10px;
    padding: 5px 7px;
}

.ezy-wishlist-button {
    background: rgba(255,255,255,.95);
    color: #171717;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    box-shadow: none;
}

.ezy-quick-add {
    background: #171717;
    color: #FFFFFF;
    width: 34px;
    height: 34px;
    border-radius: 50%;
}

.ezy-stock {
    color: #46745D;
    font-size: 11px;
}

.ezy-panel {
    background: #FFFFFF;
    border: 1px solid #EEEAE5;
    border-radius: 12px;
}

.ezy-bottom-nav {
    background: #FFFFFF;
    border-top: 1px solid #EEEAE5;
    box-shadow: 0 -3px 15px rgba(0,0,0,.025);
    z-index: 100;
}

.ezy-nav-item {
    color: #96918C;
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

@media(max-width:767px) {

    .ezy-container {
        padding-inline: 12px;
    }

    .ezy-header-inner {
        min-height: 56px;
    }

    .ezy-grid {
        grid-template-columns:
            repeat(2,minmax(0,1fr));
        gap: 10px;
    }

    .ezy-hero {
        min-height: 185px;
        padding: 20px;
    }

    .ezy-hero h1,
    .ezy-hero h2 {
        font-size: 30px;
    }

    .ezy-fashion-slide {
        aspect-ratio: 16 / 10;
    }

    .ezy-section-heading h2 {
        font-size: 19px;
    }

    .ezy-category-icon,
    .ezy-category-photo {
        width: 60px;
        height: 60px;
    }

    .ezy-product-info {
        padding: 9px;
    }
}

CSS

python - <<'PY'
from pathlib import Path
import re

base = Path("templates/base.html")
text = base.read_text()

if "</head>" not in text:
    raise SystemExit("Base template head not found.")

# Disconnect the rejected Arabian theme.
for filename in (
    "arabian-luxury.css",
    "dubai-modern.css",
):
    pattern = (
        r'<link\b[^>]*'
        + re.escape(filename)
        + r'[^>]*>'
    )

    text = re.sub(
        pattern,
        "",
        text,
        flags=re.I | re.S
    )

text = text.replace(
    "</head>",
    """
<link rel="stylesheet"
href="{% static 'css/dubai-modern.css' %}">
</head>
""",
    1
)

base.write_text(text)

# Refresh collection wording.
replacements = {
    "Timeless Elegance.": "Effortlessly Chic.",
    "Discover a world of refined style.":
        "Your style. Your everyday essentials.",
    "Discover the Collection": "Shop Now",
    "Explore Our Collections": "Shop by Category",
    "Most Desired": "Trending Now",
    "The Signature Edit": "Featured Collection",
    "The New Edit": "New Arrivals",
    "THE EZY COLLECTION": "THE STYLE EDIT",
}

for filename in (
    "templates/core/home.html",
    "templates/components/home_offer_banner.html",
    "templates/components/fashion_hero.html",
    "templates/components/visual_categories.html",
):
    path = Path(filename)

    if not path.exists():
        continue

    content = path.read_text()

    for old, new in replacements.items():
        content = content.replace(old, new)

    path.write_text(content)

print("Modern Dubai theme connected.")

# Identify the assistant launcher without
# blindly changing the chat window.
assistant = Path("static/css/assistant.css")

if assistant.exists():

    css = assistant.read_text()

    candidates = []

    for selector, rules in re.findall(
        r"([^{}]+)\{([^{}]+)\}",
        css
    ):
        selector = selector.strip()

        if not re.search(
            r"position\s*:\s*fixed",
            rules
        ):
            continue

        if re.fullmatch(
            r"[\w.#-]+",
            selector
        ) and re.search(
            r"launcher|toggle|fab|trigger",
            selector,
            re.I
        ):
            candidates.append(selector)

    candidates = sorted(set(candidates))

    if len(candidates) == 1:

        selector = candidates[0]

        with Path(
            "static/css/dubai-modern.css"
        ).open("a") as output:

            output.write(f"""

@media(max-width:767px) {{
    {selector} {{
        bottom: calc(
            92px + env(safe-area-inset-bottom)
        ) !important;
        right: 14px !important;
        width: 44px !important;
        height: 44px !important;
        background: #171717 !important;
    }}
}}

""")

        print("Assistant position updated:", selector)

    else:
        print(
            "Assistant selector not uniquely identified."
        )

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py shell <<'PY'
from django.test import Client

client = Client(HTTP_HOST="localhost")

for url in ["/", "/shop/", "/search/", "/cart/"]:

    response = client.get(url)

    assert response.status_code == 200
    assert b"dubai-modern.css" in response.content
    assert b"arabian-luxury.css" not in response.content

    print("PASS:", url)

print("Modern Dubai Boutique installed.")
PY

echo ""
echo "======================================"
echo " EZY SMART SHOP"
echo " MODERN DUBAI BOUTIQUE"
echo " INSTALLATION COMPLETED"
echo "======================================"
echo ""
echo "Starting development server on port 8010"
echo "Open http://127.0.0.1:8010/"
echo ""

python manage.py runserver 127.0.0.1:8010

