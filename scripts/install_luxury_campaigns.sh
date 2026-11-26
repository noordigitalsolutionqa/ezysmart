#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

BACKUP="backups/luxury-campaigns-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static core config "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p media/fashion-library/banners
mkdir -p templates/components
mkdir -p static/css
mkdir -p static/js

cat > core/luxury_campaigns.py <<'PY'
from pathlib import Path
from urllib.parse import urlencode

from django.conf import settings
from django.urls import reverse

from PIL import Image

from products.models import Category

from core.home_offers import homepage_offers


def campaign_image(filename):

    relative = (
        "fashion-library/banners/"
        + filename
    )

    path = Path(settings.MEDIA_ROOT) / relative

    if not path.is_file():
        return ""

    try:

        with Image.open(path) as image:

            if image.format not in {
                "JPEG", "PNG", "WEBP"
            }:
                return ""

            if image.width < 800:
                return ""

            if image.height < 500:
                return ""

            if image.width * image.height > 20_000_000:
                return ""

            image.verify()

    except (OSError, ValueError):
        return ""

    return (
        settings.MEDIA_URL.rstrip("/")
        + "/"
        + relative
    )


def luxury_campaigns(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    shop_url = reverse("products:list")

    categories = set(
        Category.objects.filter(
            is_active=True
        ).values_list("slug", flat=True)
    )

    definitions = [

        {
            "label": "THE SIGNATURE COLLECTION",
            "title": "Elegance, Redefined.",
            "description": "Discover your next favourite look.",
            "arabic": "أناقة بلا حدود",
            "button": "Explore Collection",
            "image": "signature.jpg",
            "category": "",
            "theme": "signature",
        },

        {
            "label": "THE ETHNIC EDIT",
            "title": "Timeless Traditions.",
            "description": "Beautiful styles for every occasion.",
            "arabic": "",
            "button": "Discover Sarees",
            "image": "ethnic.jpg",
            "category": "sarees",
            "theme": "ethnic",
        },

        {
            "label": "EVERYDAY LUXURY",
            "title": "The Modern Woman.",
            "description": "Effortless fashion, everyday.",
            "arabic": "",
            "button": "Shop the Edit",
            "image": "modern.jpg",
            "category": "western-wear",
            "theme": "modern",
        },

        {
            "label": "THE FINISHING TOUCH",
            "title": "Little Luxuries.",
            "description": "Complete your look with beautiful details.",
            "arabic": "",
            "button": "Shop Jewellery",
            "image": "accessories.jpg",
            "category": "jewellery",
            "theme": "accessories",
        },

    ]

    campaigns = []

    for item in definitions:

        category = item["category"]

        if category and category not in categories:
            continue

        image = campaign_image(
            item["image"]
        )

        url = shop_url

        if category:

            url += "?" + urlencode({
                "category": category
            })

        campaigns.append({
            **item,
            "image_url": image,
            "url": url
        })

    offers = homepage_offers(request).get(
        "homepage_offers", []
    )

    return {
        "luxury_campaigns": campaigns,
        "luxury_campaign_offers": offers
    }
PY

cat > templates/components/luxury_campaigns.html <<'HTML'
{% if luxury_campaigns %}

<section class="ezy-campaign"
         aria-label="Fashion collections">

    <div class="ezy-campaign-track"
         id="ezy-campaign-track"
         tabindex="0">

        {% for campaign in luxury_campaigns %}

        <article class="ezy-campaign-slide
                        campaign-{{ campaign.theme }}
                        {% if campaign.image_url %}has-photo{% endif %}">

            {% if campaign.image_url %}

            <img class="ezy-campaign-photo"
                 src="{{ campaign.image_url }}"
                 alt="{{ campaign.title }}"
                 {% if forloop.first %}
                 fetchpriority="high"
                 {% else %}
                 loading="lazy"
                 {% endif %}>

            {% endif %}

            <div class="ezy-campaign-copy">

                <span class="ezy-campaign-label">
                    {{ campaign.label }}
                </span>

                <h2>{{ campaign.title }}</h2>

                <p>{{ campaign.description }}</p>

                {% if campaign.arabic %}

                <span class="ezy-campaign-arabic"
                      lang="ar"
                      dir="rtl">

                    {{ campaign.arabic }}

                </span>

                {% endif %}

                <a class="ezy-campaign-button"
                   href="{{ campaign.url }}">

                    {{ campaign.button }}

                    <span aria-hidden="true">→</span>

                </a>

            </div>

        </article>

        {% endfor %}

    </div>

    <div class="ezy-campaign-controls"
         id="ezy-campaign-controls">
    </div>

</section>

{% endif %}


{% if luxury_campaign_offers %}

<section class="ezy-campaign-offers">

    <div class="ezy-section-heading">

        <h2>The Offer Edit</h2>

        <a href="{% url 'products:list' %}">
            Explore
        </a>

    </div>

    <div class="ezy-campaign-offer-track">

        {% for offer in luxury_campaign_offers %}

        <a class="ezy-campaign-offer"
           href="{% url 'products:detail' offer.product.slug %}">

            <img src="{{ offer.product.image.url }}"
                 alt="{{ offer.product.name }}"
                 loading="lazy">

            <div>

                <span class="ezy-campaign-discount">

                    {{ offer.discount }}% OFF

                </span>

                <strong>
                    {{ offer.product.name }}
                </strong>

                <span>
                    ₹{{ offer.product.price }}
                </span>

            </div>

        </a>

        {% endfor %}

    </div>

</section>

{% endif %}
HTML

cat > static/css/luxury-campaigns.css <<'CSS'

.ezy-campaign {
    margin: 12px 0 20px;
    min-width: 0;
}

.ezy-campaign-track {
    display: flex;
    gap: 12px;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    scrollbar-width: none;
    border-radius: 14px;
}

.ezy-campaign-track::-webkit-scrollbar {
    display: none;
}

.ezy-campaign-slide {
    position: relative;
    flex: 0 0 100%;
    min-width: 0;
    min-height: 320px;
    box-sizing: border-box;
    border-radius: 14px;
    overflow: hidden;
    scroll-snap-align: start;
    display: flex;
    align-items: center;
    isolation: isolate;
}

.campaign-signature {
    background: #EADDD0;
}

.campaign-ethnic {
    background: #E9D7CC;
}

.campaign-modern {
    background: #E7E2DC;
}

.campaign-accessories {
    background: #E7D7BC;
}

.ezy-campaign-photo {
    position: absolute;
    right: 0;
    top: 0;
    width: 56%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    z-index: -2;
}

.ezy-campaign-slide.has-photo::after {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        #EADDD0 0%,
        #EADDD0 36%,
        rgba(234,221,208,.9) 43%,
        rgba(234,221,208,0) 70%
    );
    z-index: -1;
}

.ezy-campaign-copy {
    width: 70%;
    padding: 34px;
    box-sizing: border-box;
}

.ezy-campaign-slide.has-photo
.ezy-campaign-copy {
    width: 57%;
}

.ezy-campaign-label {
    display: block;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #6F5843;
    margin-bottom: 14px;
}

.ezy-campaign-copy h2 {
    font-family: Georgia, serif;
    font-size: clamp(32px, 5vw, 56px);
    font-weight: 400;
    line-height: 1.05;
    letter-spacing: -1.2px;
    color: #171717;
    margin: 0 0 12px;
}

.ezy-campaign-copy p {
    color: #65584C;
    font-size: 14px;
    line-height: 1.6;
    margin: 0 0 12px;
}

.ezy-campaign-arabic {
    display: block;
    width: fit-content;
    color: #786047;
    font-size: 15px;
    margin-bottom: 18px;
}

.ezy-campaign-button {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    background: #171717;
    color: #FFFFFF;
    text-decoration: none;
    padding: 12px 18px;
    border-radius: 7px;
    font-size: 12px;
    font-weight: 600;
}

.ezy-campaign-controls {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 3px;
    margin-top: 5px;
}

.ezy-campaign-dot {
    display: grid;
    place-items: center;
    width: 30px;
    height: 30px;
    border: 0;
    padding: 0;
    background: transparent;
    cursor: pointer;
}

.ezy-campaign-dot::after {
    content: "";
    width: 6px;
    height: 6px;
    background: #D8CCC0;
    border-radius: 10px;
}

.ezy-campaign-dot.active::after {
    width: 20px;
    background: #171717;
}

.ezy-campaign-offers {
    margin: 22px 0;
}

.ezy-campaign-offer-track {
    display: flex;
    gap: 12px;
    overflow-x: auto;
    scrollbar-width: none;
}

.ezy-campaign-offer {
    flex: 0 0 240px;
    display: flex;
    align-items: center;
    gap: 12px;
    background: #FFFFFF;
    border: 1px solid #EBE5DF;
    border-radius: 10px;
    padding: 10px;
    text-decoration: none;
    color: #171717;
}

.ezy-campaign-offer img {
    width: 76px;
    height: 100px;
    object-fit: contain;
    background: #F4EEE8;
    border-radius: 6px;
}

.ezy-campaign-offer strong {
    display: block;
    font-size: 12px;
    line-height: 1.4;
    margin: 7px 0;
}

.ezy-campaign-discount {
    display: inline-block;
    background: #171717;
    color: #FFFFFF;
    padding: 4px 7px;
    border-radius: 4px;
    font-size: 10px;
}

@media(max-width:767px) {

    .ezy-campaign-slide {
        min-height: 220px;
    }

    .ezy-campaign-copy {
        padding: 20px;
        width: 85%;
    }

    .ezy-campaign-slide.has-photo
    .ezy-campaign-copy {
        width: 62%;
        padding: 17px;
    }

    .ezy-campaign-copy h2 {
        font-size: 29px;
        letter-spacing: -.7px;
    }

    .ezy-campaign-copy p {
        font-size: 12px;
    }

    .ezy-campaign-label {
        font-size: 9px;
        letter-spacing: 1.4px;
    }

    .ezy-campaign-arabic {
        font-size: 12px;
    }

    .ezy-campaign-button {
        padding: 11px 13px;
        font-size: 11px;
    }

    .ezy-campaign-offer {
        flex-basis: 210px;
    }
}

CSS

cat > static/js/luxury-campaigns.js <<'JS'

document.addEventListener("DOMContentLoaded", () => {

    const track = document.getElementById(
        "ezy-campaign-track"
    );

    const controls = document.getElementById(
        "ezy-campaign-controls"
    );

    if (!track || !controls) return;

    const slides = Array.from(track.children);

    if (slides.length < 2) return;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const dots = [];

    function activate(index) {

        dots.forEach((dot, position) => {

            const active = position === index;

            dot.classList.toggle("active", active);

            dot.setAttribute(
                "aria-pressed",
                String(active)
            );

        });

    }

    slides.forEach((slide, index) => {

        const button = document.createElement(
            "button"
        );

        button.type = "button";

        button.className = "ezy-campaign-dot";

        button.setAttribute(
            "aria-label",
            `View collection ${index + 1}`
        );

        button.addEventListener("click", () => {

            track.scrollTo({

                left:
                    slide.offsetLeft
                    - slides[0].offsetLeft,

                behavior:
                    reducedMotion ? "auto" : "smooth"

            });

        });

        controls.appendChild(button);

        dots.push(button);

    });

    let pending = false;

    track.addEventListener("scroll", () => {

        if (pending) return;

        pending = true;

        requestAnimationFrame(() => {

            const position = track.scrollLeft;

            let nearest = 0;
            let distance = Infinity;

            slides.forEach((slide, index) => {

                const offset =
                    slide.offsetLeft
                    - slides[0].offsetLeft;

                const difference = Math.abs(
                    position - offset
                );

                if (difference < distance) {

                    nearest = index;
                    distance = difference;

                }

            });

            activate(nearest);

            pending = false;

        });

    }, {passive: true});

    activate(0);

});

JS

python - <<'PY'
from pathlib import Path
import re
import hashlib

settings = Path("config/settings.py")

text = settings.read_text()

processor = (
    "core.luxury_campaigns.luxury_campaigns"
)

if processor not in text:

    text += """

# Luxury fashion campaigns
TEMPLATES[0]["OPTIONS"]["context_processors"] += [
    "core.luxury_campaigns.luxury_campaigns"
]

"""

    compile(text, str(settings), "exec")

    settings.write_text(text)

home = Path("templates/core/home.html")

text = home.read_text()

new_include = (
    "{% include "
    "'components/luxury_campaigns.html' %}"
)

if new_include not in text:

    pattern = (
        r"{%\s*include\s+"
        r"['\"]components/"
        r"(?:home_offer_banner|fashion_hero|offer_banner)"
        r"\.html['\"]\s*%}"
    )

    matches = list(re.finditer(pattern, text))

    if len(matches) != 1:

        raise SystemExit(
            "Homepage banner structure differs. "
            "Original homepage preserved. "
            "Send templates/core/home.html."
        )

    text = re.sub(
        pattern,
        new_include,
        text,
        count=1
    )

    home.write_text(text)

base = Path("templates/base.html")

text = base.read_text()

css = Path("static/css/luxury-campaigns.css")

js = Path("static/js/luxury-campaigns.js")

css_version = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

js_version = hashlib.sha256(
    js.read_bytes()
).hexdigest()[:12]

if "</head>" not in text or "</body>" not in text:

    raise SystemExit(
        "Base template structure differs."
    )

text = re.sub(
    r'<link\b[^>]*luxury-campaigns\.css[^>]*>',
    "",
    text,
    flags=re.I | re.S
)

text = re.sub(
    r'<script\b[^>]*luxury-campaigns\.js[^>]*>'
    r'\s*</script>',
    "",
    text,
    flags=re.I | re.S
)

css_link = (
    '<link rel="stylesheet" href="'
    "{% static 'css/luxury-campaigns.css' %}"
    f'?v={css_version}">'
)

js_link = (
    '<script defer src="'
    "{% static 'js/luxury-campaigns.js' %}"
    f'?v={js_version}"></script>'
)

text = text.replace(
    "</head>",
    css_link + "\n</head>",
    1
)

text = text.replace(
    "</body>",
    js_link + "\n</body>",
    1
)

base.write_text(text)

print("Luxury campaign system activated.")
print("CSS version:", css_version)
print("JavaScript version:", js_version)

PY

python manage.py check

python manage.py collectstatic --noinput

python manage.py shell <<'PY'
from django.test import Client
from django.test.utils import setup_test_environment

setup_test_environment()

client = Client(HTTP_HOST="localhost")

response = client.get("/")

assert response.status_code == 200

assert b"ezy-campaign-track" in response.content

assert b"luxury-campaigns.css?v=" in response.content

campaigns = response.context.get(
    "luxury_campaigns", []
)

print("\nHOMEPAGE CAMPAIGN VERIFICATION")
print("=" * 45)

for campaign in campaigns:

    print(
        campaign["title"],
        "|",
        "PHOTO READY"
        if campaign["image_url"]
        else "FALLBACK BANNER"
    )

print("Total campaigns:", len(campaigns))

print(
    "Photographic campaigns:",
    sum(
        bool(item["image_url"])
        for item in campaigns
    )
)

print(
    "Eligible product offers:",
    len(
        response.context.get(
            "luxury_campaign_offers", []
        )
    )
)

for url in ["/shop/", "/search/", "/cart/"]:

    result = client.get(url)

    assert result.status_code == 200, url

    print("PASS:", url)

print("PASS: Luxury homepage campaigns")

PY

python manage.py test

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " LUXURY CAMPAIGNS INSTALLED"
echo "========================================"
echo ""
echo "Banner photography directory:"
echo "$HOME/ezy-smart-shop/media/fashion-library/banners"
echo ""
echo "Installation completed."
echo ""

