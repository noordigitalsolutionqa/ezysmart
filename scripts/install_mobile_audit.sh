#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

echo "Checking existing project..."

python manage.py check
python manage.py test

BACKUP="backups/mobile-audit-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r templates static config core "$BACKUP/"

mkdir -p static/css
mkdir -p static/js
mkdir -p docs/mobile-audit

echo "Backup: $BACKUP"

# ========================================
# MOBILE RESPONSIVE REFINEMENTS
# ========================================

cat > static/css/mobile-refinement.css <<'CSS'

:root {
    --ezy-safe-bottom: env(safe-area-inset-bottom, 0px);
    --ezy-safe-top: env(safe-area-inset-top, 0px);
}

*,
*::before,
*::after {
    box-sizing: border-box;
}

img,
video,
canvas {
    max-width: 100%;
}

.ezy-container,
.ezy-grid,
.ezy-product-card,
.luxe-bag-item,
.luxe-account-panel,
.luxe-tracking-panel {
    min-width: 0;
}

.ezy-product-name,
.luxe-bag-name,
.luxe-account-order,
.luxe-tracking-number {
    overflow-wrap: anywhere;
}

@media(max-width:767px) {

    .ezy-container {
        width: 100%;
        max-width: 100%;
    }

    .ezy-grid {
        grid-template-columns:
            repeat(2,minmax(0,1fr));
    }

    .ezy-header-inner {
        min-width: 0;
    }

    .ezy-header-actions {
        flex-shrink: 0;
    }

    .ezy-search-field {
        min-width: 0;
    }

    .ezy-search-field input {
        width: 100%;
        min-width: 0;
    }

    input:not([type="checkbox"]):not([type="radio"]):not([type="hidden"]),
    select,
    textarea {
        max-width: 100%;
        font-size: 16px;
    }

    .ezy-nav-item {
        min-width: 0;
        min-height: 48px;
    }

    .ezy-nav-item span {
        white-space: nowrap;
    }

    .ezy-icon-button {
        min-width: 40px;
        min-height: 40px;
    }

    .luxe-bag-quantity button {
        min-height: 44px;
    }

    .luxe-account-menu > a {
        min-height: 48px;
    }

    .luxe-bag-checkout,
    .luxe-account-outline,
    .luxe-account-logout {
        min-height: 44px;
    }

    .luxe-bag-sticky {
        bottom: var(--ezy-purchase-offset,
            calc(72px + var(--ezy-safe-bottom))
        );
    }

    .ezy-assistant-launcher-v2 {
        bottom: var(--ezy-assistant-offset,
            calc(90px + var(--ezy-safe-bottom))
        ) !important;
    }

    .ezy-assistant-panel-v2 {
        bottom: var(--ezy-chat-offset,
            calc(148px + var(--ezy-safe-bottom))
        ) !important;

        max-height: max(
            140px,
            calc(
                100dvh - var(--ezy-chat-offset,148px) - 16px
            )
        ) !important;
    }

}

@media(max-width:359px) {

    .ezy-grid {
        gap: 8px;
    }

    .ezy-brand {
        font-size: 13px;
    }

    .ezy-nav-item {
        font-size: 9px;
    }

    .luxe-bag-item {
        grid-template-columns:
            78px minmax(0,1fr);
        gap: 8px;
    }

    .luxe-account-stats span {
        font-size: 10px;
    }

}

CSS

# ========================================
# AUTOMATIC FIXED ELEMENT POSITIONING
# ========================================

cat > static/js/mobile-layout.js <<'JS'

(() => {

    function visible(element) {

        if (!element) return false;

        const style = getComputedStyle(element);
        const rect = element.getBoundingClientRect();

        return (
            style.display !== "none" &&
            style.visibility !== "hidden" &&
            rect.width > 0 &&
            rect.height > 0
        );

    }

    function fixed(element) {

        return visible(element) &&
            getComputedStyle(element).position === "fixed";

    }

    function adjustLayout() {

        const root = document.documentElement;

        if (window.innerWidth > 767) {

            [
                "--ezy-purchase-offset",
                "--ezy-assistant-offset",
                "--ezy-chat-offset"
            ].forEach(property => {

                root.style.removeProperty(property);

            });

            return;

        }

        const height = window.innerHeight;

        const nav = document.querySelector(
            ".ezy-bottom-nav"
        );

        const navHeight = fixed(nav)
            ? Math.max(
                0,
                height - nav.getBoundingClientRect().top
            )
            : 0;

        root.style.setProperty(
            "--ezy-purchase-offset",
            `${navHeight}px`
        );

        let occupied = navHeight;

        document.querySelectorAll(

            ".luxe-bag-sticky, " +
            ".ezy-sticky-purchase, " +
            ".luxe-detail-sticky, " +
            ".sticky-purchase"

        ).forEach(element => {

            if (!fixed(element)) return;

            const rect =
                element.getBoundingClientRect();

            if (rect.bottom >= height - 250) {

                occupied = Math.max(
                    occupied,
                    height - rect.top
                );

            }

        });

        const launcherOffset = occupied + 14;

        root.style.setProperty(
            "--ezy-assistant-offset",
            `${launcherOffset}px`
        );

        root.style.setProperty(
            "--ezy-chat-offset",
            `${launcherOffset + 58}px`
        );

    }

    let frame = 0;

    function schedule() {

        cancelAnimationFrame(frame);

        frame = requestAnimationFrame(
            adjustLayout
        );

    }

    document.addEventListener(
        "DOMContentLoaded",
        () => {

            schedule();

            if ("ResizeObserver" in window) {

                const observer =
                    new ResizeObserver(schedule);

                document.querySelectorAll(

                    ".ezy-bottom-nav, " +
                    ".luxe-bag-sticky, " +
                    ".ezy-sticky-purchase, " +
                    ".luxe-detail-sticky"

                ).forEach(element => {

                    observer.observe(element);

                });

            }

        }
    );

    window.addEventListener(
        "resize",
        schedule
    );

    window.addEventListener(
        "pageshow",
        schedule
    );

    window.addEventListener(
        "load",
        schedule
    );

})();

JS

# ========================================
# LIVE MOBILE DIAGNOSTIC PANEL
# ========================================

cat > static/js/mobile-audit.js <<'JS'

(() => {

    const parameters = new URLSearchParams(
        window.location.search
    );

    if (parameters.get("ui_audit") !== "1") {
        return;
    }

    function visible(element) {

        const rect = element.getBoundingClientRect();

        const style = getComputedStyle(element);

        return (
            rect.width > 0 &&
            rect.height > 0 &&
            style.display !== "none" &&
            style.visibility !== "hidden"
        );

    }

    function identify(element) {

        const id = element.id
            ? "#" + element.id
            : "";

        const classes =
            typeof element.className === "string"
                ? element.className
                    .trim()
                    .split(/\s+/)
                    .filter(Boolean)
                    .slice(0,3)
                    .join(".")
                : "";

        return (

            element.tagName.toLowerCase() +

            id +

            (classes ? "." + classes : "")

        );

    }

    function intersects(a,b) {

        return (

            a.left < b.right &&
            a.right > b.left &&
            a.top < b.bottom &&
            a.bottom > b.top

        );

    }

    function insideScroller(element) {

        let parent = element.parentElement;

        while (
            parent &&
            parent !== document.body
        ) {

            const style =
                getComputedStyle(parent);

            if (
                ["auto","scroll","hidden","clip"]
                .includes(style.overflowX)
            ) {

                return true;

            }

            parent = parent.parentElement;

        }

        return false;

    }

    function audit() {

        const width =
            document.documentElement.clientWidth;

        const height = window.innerHeight;

        const overflow = [];
        const brokenImages = [];
        const pendingImages = [];
        const smallTargets = [];
        const unlabeledInputs = [];
        const fixedElements = [];
        const overlaps = [];

        document.querySelectorAll("body *")
        .forEach(element => {

            if (
                element.closest("#ezy-ui-audit")
                || !visible(element)
            ) return;

            const rect =
                element.getBoundingClientRect();

            if (

                (
                    rect.right > width + 2
                    || rect.left < -2
                )

                && !insideScroller(element)

            ) {

                overflow.push({

                    element: identify(element),

                    width: Math.round(rect.width),

                    left: Math.round(rect.left),

                    right: Math.round(rect.right)

                });

            }

            if (
                getComputedStyle(element).position
                === "fixed"
            ) {

                fixedElements.push({

                    element: identify(element),

                    rect: {

                        left: rect.left,
                        right: rect.right,
                        top: rect.top,
                        bottom: rect.bottom

                    }

                });

            }

        });

        document.querySelectorAll("img")
        .forEach(image => {

            if (!visible(image)) return;

            if (
                image.complete &&
                image.naturalWidth === 0
            ) {

                brokenImages.push(
                    identify(image)
                );

            } else if (!image.complete) {

                pendingImages.push(
                    identify(image)
                );

            }

        });

        document.querySelectorAll(

            "button, a[href], input, select, textarea"

        ).forEach(element => {

            if (

                !visible(element) ||

                element.closest("#ezy-ui-audit") ||

                element.disabled

            ) return;

            const rect =
                element.getBoundingClientRect();

            if (
                rect.width < 24 ||
                rect.height < 24
            ) {

                smallTargets.push({

                    element: identify(element),

                    width: Math.round(rect.width),

                    height: Math.round(rect.height)

                });

            }

        });

        document.querySelectorAll(

            'input:not([type="hidden"]):not([type="submit"]):not([type="button"]):not([type="reset"]), select, textarea'

        ).forEach(element => {

            if (!visible(element)) return;

            const labelled = (

                element.labels?.length ||

                element.getAttribute("aria-label") ||

                element.getAttribute("aria-labelledby")

            );

            if (!labelled) {

                unlabeledInputs.push(
                    identify(element)
                );

            }

        });

        for (
            let i = 0;
            i < fixedElements.length;
            i++
        ) {

            for (
                let j = i + 1;
                j < fixedElements.length;
                j++
            ) {

                const first = fixedElements[i];
                const second = fixedElements[j];

                if (
                    intersects(
                        first.rect,
                        second.rect
                    )
                ) {

                    overlaps.push({

                        first: first.element,

                        second: second.element

                    });

                }

            }

        }

        const navigation =
            performance.getEntriesByType(
                "navigation"
            )[0];

        return {

            page: window.location.pathname,

            timestamp: new Date().toISOString(),

            viewport: {

                width,
                height,

                device_pixel_ratio:
                    window.devicePixelRatio

            },

            viewport_meta: Boolean(

                document.querySelector(
                    'meta[name="viewport"]'
                )

            ),

            horizontal_overflow_pixels: Math.max(

                0,

                document.documentElement.scrollWidth
                - width

            ),

            broken_images: brokenImages,

            pending_images: pendingImages,

            overflow_elements: overflow,

            small_touch_targets: smallTargets,

            unlabeled_inputs: unlabeledInputs,

            fixed_elements: fixedElements,

            possible_fixed_overlaps: overlaps,

            navigation_ms: navigation

                ? Math.round(
                    navigation.duration
                )

                : null

        };

    }

    function showPanel() {

        if (
            document.getElementById(
                "ezy-ui-audit"
            )
        ) return;

        const panel =
            document.createElement("section");

        panel.id = "ezy-ui-audit";

        panel.setAttribute(
            "aria-label",
            "Mobile diagnostic report"
        );

        const title =
            document.createElement("h2");

        title.textContent =
            "EZY Mobile UI Audit";

        const output =
            document.createElement("pre");

        const controls =
            document.createElement("div");

        let report = null;

        function refresh() {

            report = audit();

            output.textContent = [

                "Viewport: " +
                    report.viewport.width +
                    " × " +
                    report.viewport.height,

                "Horizontal overflow: " +
                    report.horizontal_overflow_pixels +
                    "px",

                "Broken images: " +
                    report.broken_images.length,

                "Pending images: " +
                    report.pending_images.length,

                "Overflow elements: " +
                    report.overflow_elements.length,

                "Small touch targets: " +
                    report.small_touch_targets.length,

                "Unlabelled inputs: " +
                    report.unlabeled_inputs.length,

                "Possible fixed overlaps: " +
                    report.possible_fixed_overlaps.length,

                "Viewport meta: " +
                    report.viewport_meta,

                "Navigation time: " +
                    report.navigation_ms +
                    "ms"

            ].join("\n");

        }

        function button(label, action) {

            const element =
                document.createElement("button");

            element.type = "button";

            element.textContent = label;

            element.addEventListener(
                "click",
                action
            );

            controls.appendChild(element);

        }

        button("Scan Again", refresh);

        button("Export JSON", () => {

            if (!report) return;

            const blob = new Blob(

                [JSON.stringify(report,null,2)],

                {type:"application/json"}

            );

            const url =
                URL.createObjectURL(blob);

            const link =
                document.createElement("a");

            link.href = url;

            link.download =
                "ezy-mobile-audit-" +
                Date.now() +
                ".json";

            link.click();

            setTimeout(
                () => URL.revokeObjectURL(url),
                1000
            );

        });

        button("Close", () => {

            panel.remove();

        });

        panel.append(
            title,
            output,
            controls
        );

        document.body.appendChild(panel);

        refresh();

    }

    if (
        document.readyState === "complete"
    ) {

        showPanel();

    } else {

        window.addEventListener(
            "load",
            showPanel,
            {once:true}
        );

    }

})();

JS

cat > static/css/mobile-audit.css <<'CSS'

#ezy-ui-audit {
    position: fixed;
    top: 12px;
    left: 12px;
    right: 12px;
    max-width: 440px;
    max-height: 65dvh;
    overflow: auto;
    margin: auto;
    z-index: 99999;
    padding: 18px;
    background: #171717;
    color: #FFFFFF;
    border: 1px solid #B89B78;
    border-radius: 12px;
    box-shadow: 0 8px 35px #00000040;
    font-family: system-ui,sans-serif;
}

#ezy-ui-audit h2 {
    color: #FFFFFF;
    font-size: 18px;
    margin: 0 0 15px;
}

#ezy-ui-audit pre {
    color: #F4EEE8;
    white-space: pre-wrap;
    font-size: 12px;
    line-height: 1.8;
}

#ezy-ui-audit button {
    min-height: 40px;
    padding: 9px 12px;
    margin: 4px;
    border: 0;
    border-radius: 6px;
    background: #EADDD0;
    color: #171717;
    font-size: 12px;
    cursor: pointer;
}

CSS

# ========================================
# DEVELOPMENT-ONLY AUDIT ACTIVATION
# ========================================

cat > core/mobile_audit.py <<'PY'
from django.conf import settings


def mobile_audit_context(request):

    return {

        "ezy_mobile_audit_enabled":
            bool(settings.DEBUG)

    }
PY

rollback() {

    echo "Verification failed. Restoring configuration."

    cp "$BACKUP/templates/base.html" \
       templates/base.html

    cp "$BACKUP/config/settings.py" \
       config/settings.py

    if [ -f "$BACKUP/core/test_mobile_audit.py" ]; then

        cp "$BACKUP/core/test_mobile_audit.py" \
           core/test_mobile_audit.py

    else

        rm -f core/test_mobile_audit.py

    fi

    echo "Previous active configuration restored."

}

trap 'rollback' ERR

python - <<'PY'
from pathlib import Path
import hashlib
import re

settings = Path("config/settings.py")
source = settings.read_text()

marker = "# EZY MOBILE AUDIT CONTEXT"

if marker not in source:

    source += """

# EZY MOBILE AUDIT CONTEXT

for engine in TEMPLATES:

    if engine.get("BACKEND", "").endswith("DjangoTemplates"):

        processors = engine.setdefault(
            "OPTIONS", {}
        ).setdefault(
            "context_processors", []
        )

        processor = "core.mobile_audit.mobile_audit_context"

        if processor not in processors:

            processors.append(processor)

"""

    compile(source,str(settings),"exec")
    settings.write_text(source)

base = Path("templates/base.html")
text = base.read_text()

if "</head>" not in text or "</body>" not in text:

    raise SystemExit(
        "Base template structure not recognised."
    )

start = "<!-- EZY MOBILE AUDIT START -->"
end = "<!-- EZY MOBILE AUDIT END -->"

text = re.sub(

    re.escape(start) + r".*?" + re.escape(end),

    "",

    text,

    flags=re.S

)

text = re.sub(

    r'<link\b[^>]*mobile-refinement\.css[^>]*>',

    "",

    text,

    flags=re.I | re.S

)

text = re.sub(

    r'<script\b[^>]*mobile-layout\.js[^>]*>\s*</script>',

    "",

    text,

    flags=re.I | re.S

)

def version(path):

    return hashlib.sha256(

        Path("static",path).read_bytes()

    ).hexdigest()[:12]


css_version = version(
    "css/mobile-refinement.css"
)

js_version = version(
    "js/mobile-layout.js"
)

head = (

    '<link rel="stylesheet" href="'
    "{% static 'css/mobile-refinement.css' %}"
    f'?v={css_version}">\n'

)

body = (

    '<script defer src="'
    "{% static 'js/mobile-layout.js' %}"
    f'?v={js_version}"></script>\n'

)

audit = """

<!-- EZY MOBILE AUDIT START -->

{% if ezy_mobile_audit_enabled %}

<link rel="stylesheet"
      href="{% static 'css/mobile-audit.css' %}">

<script defer
        src="{% static 'js/mobile-audit.js' %}">
</script>

{% endif %}

<!-- EZY MOBILE AUDIT END -->

"""

text = text.replace(

    "</head>",

    head + "</head>",

    1

)

text = text.replace(

    "</body>",

    body + audit + "</body>",

    1

)

if not re.search(

    r'<meta\b[^>]*name\s*=\s*["\']viewport["\']',

    text,

    flags=re.I

):

    text = text.replace(

        "</head>",

        '<meta name="viewport" '
        'content="width=device-width, initial-scale=1">\n'
        '</head>',

        1

    )

base.write_text(text)

print("Mobile refinement activated.")
print("Development-only diagnostic panel connected.")

PY

# ========================================
# AUTOMATED TESTS
# ========================================

cat > core/test_mobile_audit.py <<'PY'
from django.test import TestCase, override_settings
from django.urls import reverse


class MobileAuditTests(TestCase):

    def test_homepage_mobile_assets(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            "mobile-refinement.css"
        )

        self.assertContains(
            response,
            "mobile-layout.js"
        )

    def test_viewport_configuration(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            'name="viewport"'
        )

    @override_settings(DEBUG=True)
    def test_debug_audit_enabled(self):

        response = self.client.get("/")

        self.assertContains(
            response,
            "mobile-audit.js"
        )

    @override_settings(DEBUG=False)
    def test_production_audit_disabled(self):

        response = self.client.get("/")

        self.assertNotContains(
            response,
            "mobile-audit.js"
        )

    def test_catalogue_available(self):

        response = self.client.get(
            reverse("products:list")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_search_available(self):

        response = self.client.get(
            reverse("discovery:search")
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_bag_available(self):

        response = self.client.get(
            reverse("cart:detail")
        )

        self.assertEqual(
            response.status_code,
            200
        )

PY

python manage.py check

if command -v node >/dev/null 2>&1; then

    node --check static/js/mobile-layout.js
    node --check static/js/mobile-audit.js

fi

python manage.py test core.test_mobile_audit

python manage.py test

python manage.py collectstatic --noinput

trap - ERR

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " MOBILE UI AUDIT INSTALLED"
echo "========================================"
echo ""
echo "Add ?ui_audit=1 to a development page."
echo "Use Scan Again to refresh the report."
echo "Use Export JSON to save the results."
echo ""
echo "Backup: $BACKUP"
echo "No additional server started."
echo ""

