#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"
source venv/bin/activate

echo "Checking previous development phases..."

python manage.py check
python manage.py test

BACKUP="backups/assistant-v2-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP"
cp -r assistant templates static "$BACKUP/"

echo "Backup saved: $BACKUP"

mkdir -p static/css
mkdir -p static/js

cat > static/css/assistant-v2.css <<'CSS'

:root {
    --ezy-assistant-black: #171717;
    --ezy-assistant-gold: #B89B78;
    --ezy-assistant-cream: #F4EEE8;
    --ezy-assistant-white: #FFFFFF;
}

.ezy-assistant-launcher-v2 {
    position: fixed !important;
    right: 16px !important;
    bottom: 24px !important;
    width: 52px !important;
    height: 52px !important;
    min-width: 52px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background: #171717 !important;
    color: #FFFFFF !important;
    border: 1px solid #B89B78 !important;
    box-shadow: 0 5px 20px #00000020;
    z-index: 110 !important;
    cursor: pointer;
}

.ezy-assistant-launcher-v2 svg {
    width: 23px;
    height: 23px;
}

.ezy-assistant-panel-v2 {
    box-sizing: border-box;
    max-width: calc(100vw - 24px) !important;
    width: 370px;
    max-height: min(620px, 75dvh) !important;
    background: #FFFFFF;
    border: 1px solid #E5DCD3;
    border-radius: 16px !important;
    box-shadow: 0 12px 50px #00000020;
    overflow: hidden;
    z-index: 120 !important;
}

.ezy-assistant-header-v2 {
    background: #171717 !important;
    color: #FFFFFF !important;
    padding: 16px !important;
}

.ezy-assistant-header-v2 button {
    color: #FFFFFF;
}

.ezy-assistant-messages-v2 {
    background: #FCFBF9 !important;
    padding: 14px;
    overflow-y: auto;
    overscroll-behavior: contain;
    min-height: 0;
}

.ezy-assistant-panel-v2 input,
.ezy-assistant-panel-v2 textarea {
    box-sizing: border-box;
    min-height: 44px;
    max-width: 100%;
    border: 1px solid #DED6CE;
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 16px;
    background: #FFFFFF;
    color: #171717;
}

.ezy-assistant-panel-v2 button[type="submit"] {
    background: #171717;
    color: #FFFFFF;
    border: 0;
    border-radius: 8px;
    min-height: 44px;
    padding: 10px 15px;
}

.ezy-assistant-panel-v2 a {
    overflow-wrap: anywhere;
}

.ezy-assistant-shortcuts {
    padding: 12px;
    border-bottom: 1px solid #EBE5DF;
    background: #F4EEE8;
}

.ezy-assistant-shortcuts strong {
    display: block;
    font-size: 11px;
    color: #65513D;
    margin-bottom: 8px;
    letter-spacing: .5px;
}

.ezy-assistant-shortcut-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}

.ezy-assistant-shortcut-grid button {
    background: #FFFFFF;
    color: #171717;
    border: 1px solid #DED6CE;
    border-radius: 20px;
    padding: 8px 11px;
    font-size: 11px;
    cursor: pointer;
}

.ezy-assistant-shortcut-grid button:hover {
    background: #EADDD0;
}

.ezy-assistant-language-note {
    font-size: 10px;
    line-height: 1.5;
    color: #65584C;
    margin: 10px 0 0;
}

.ezy-assistant-panel-v2 :focus-visible,
.ezy-assistant-launcher-v2:focus-visible {
    outline: 2px solid #B89B78;
    outline-offset: 3px;
}

@media(max-width:767px) {

    .ezy-assistant-launcher-v2 {
        right: 14px !important;
        bottom: calc(
            90px + env(safe-area-inset-bottom)
        ) !important;
        width: 46px !important;
        height: 46px !important;
        min-width: 46px !important;
    }

    body:has(.luxe-bag-sticky)
    .ezy-assistant-launcher-v2,

    body:has(.ezy-sticky-purchase)
    .ezy-assistant-launcher-v2 {
        bottom: calc(
            170px + env(safe-area-inset-bottom)
        ) !important;
    }

    .ezy-assistant-panel-v2 {
        position: fixed !important;
        left: 12px !important;
        right: 12px !important;
        bottom: calc(
            148px + env(safe-area-inset-bottom)
        ) !important;
        width: auto !important;
        max-height: calc(
            100dvh - 180px
        ) !important;
    }

}

CSS

cat > static/js/assistant-v2.js <<'JS'

document.addEventListener("DOMContentLoaded", () => {

    const findFirst = selectors => {

        for (const selector of selectors) {

            const element =
                document.querySelector(selector);

            if (element) return element;

        }

        return null;

    };

    const launcher = findFirst([

        "#assistant-toggle",
        "#assistant-launcher",
        "#assistant-button",
        "#assistant-fab",
        ".assistant-toggle",
        ".assistant-launcher",
        ".assistant-fab",
        ".assistant-trigger",
        ".ezy-assistant-toggle",
        ".ezy-assistant-launcher",
        "[data-assistant-toggle]"

    ]);

    const panel = findFirst([

        "#assistant-panel",
        "#assistant-window",
        "#assistant-chat",
        ".assistant-panel",
        ".assistant-window",
        ".assistant-chat-panel",
        ".ezy-assistant-panel",
        "[data-assistant-panel]"

    ]);

    if (launcher) {

        launcher.classList.add(
            "ezy-assistant-launcher-v2"
        );

        if (!launcher.hasAttribute("aria-label")) {

            launcher.setAttribute(
                "aria-label",
                "Open shopping assistant"
            );

        }

    }

    if (!panel) {

        console.warn(
            "EZY Assistant V2: existing panel not identified."
        );

        return;

    }

    panel.classList.add(
        "ezy-assistant-panel-v2"
    );

    const header = panel.querySelector(

        ".assistant-header, " +
        ".ezy-assistant-header, " +
        "[data-assistant-header], header"

    );

    if (header) {

        header.classList.add(
            "ezy-assistant-header-v2"
        );

    }

    const messages = panel.querySelector(

        "#assistant-messages, " +
        ".assistant-messages, " +
        ".ezy-assistant-messages, " +
        "[data-assistant-messages]"

    );

    if (messages) {

        messages.classList.add(
            "ezy-assistant-messages-v2"
        );

    }

    const input = panel.querySelector(

        'input[name="message"], ' +
        '#assistant-input, ' +
        '.assistant-input, ' +
        'textarea[name="message"], ' +
        'input[type="text"]'

    );

    if (!input) return;

    if (
        panel.querySelector(
            ".ezy-assistant-shortcuts"
        )
    ) return;

    const shortcuts = [

        ["Under ₹500", "Show products under 500"],
        ["Under ₹1000", "Show products under 1000"],
        ["Kurtis", "Show kurtis"],
        ["Sarees", "Show sarees"],
        ["Handbags", "Show handbags"],
        ["Jewellery", "Show jewellery"],
        ["New Arrivals", "Show new arrivals"],
        ["My Orders", "Show my orders"]

    ];

    const container =
        document.createElement("section");

    container.className =
        "ezy-assistant-shortcuts";

    const title =
        document.createElement("strong");

    title.textContent =
        "QUICK SHOPPING SUGGESTIONS";

    container.appendChild(title);

    const grid =
        document.createElement("div");

    grid.className =
        "ezy-assistant-shortcut-grid";

    shortcuts.forEach(([label, query]) => {

        const button =
            document.createElement("button");

        button.type = "button";
        button.textContent = label;

        button.addEventListener("click", () => {

            input.value = query;

            input.dispatchEvent(
                new Event(
                    "input",
                    { bubbles: true }
                )
            );

            input.focus();

        });

        grid.appendChild(button);

    });

    container.appendChild(grid);

    const note =
        document.createElement("p");

    note.className =
        "ezy-assistant-language-note";

    note.textContent =
        "English • Malayalam • Manglish keywords";

    container.appendChild(note);

    if (header) {

        header.insertAdjacentElement(
            "afterend",
            container
        );

    } else if (messages) {

        messages.insertAdjacentElement(
            "beforebegin",
            container
        );

    } else {

        panel.prepend(container);

    }

});

JS

cat > assistant/language.py <<'PY'
import re
import unicodedata


KEYWORDS = {

    "സാരി": "saree",
    "സാരികൾ": "sarees",
    "കുർത്തി": "kurti",
    "കുർത്തികൾ": "kurtis",
    "ചുരിദാർ": "salwar suit",
    "ബാഗ്": "bag",
    "ഹാൻഡ്ബാഗ്": "handbag",
    "ആഭരണങ്ങൾ": "jewellery",
    "ചെരുപ്പ്": "footwear",
    "മേക്കപ്പ്": "makeup",
    "വില": "price",
    "ഡെലിവറി": "delivery",
    "ഓർഡർ": "order",
    "ഓർഡറുകൾ": "orders",
    "എന്റെ": "my",
    "താഴെ": "under",
    "വേണം": "want",
    "കാണിക്കൂ": "show",

    "saree venam": "show sarees",
    "kurti venam": "show kurtis",
    "bag venam": "show handbags",
    "churidar": "salwar suit",
    "churithar": "salwar suit",
    "cheruppu": "footwear",
    "ente order": "my order",
    "ente orders": "my orders",
    "order evide": "order status",
    "order evideya": "order status",
    "ethra vila": "price",
    "vila": "price",
    "kurav": "under",
    "thazhe": "under",
    "venam": "want",
    "kanikku": "show",

}


def normalize_shopping_language(message):

    if not isinstance(message, str):
        return ""

    message = unicodedata.normalize(
        "NFKC",
        message
    ).casefold()

    message = "".join(

        str(unicodedata.decimal(char))
        if char.isdecimal()
        else char

        for char in message

    )

    for original in sorted(
        KEYWORDS,
        key=len,
        reverse=True
    ):

        pattern = (
            r"(?<!\w)"
            + re.escape(original)
            + r"(?!\w)"
        )

        message = re.sub(
            pattern,
            KEYWORDS[original],
            message
        )

    message = re.sub(
        r"(\d+)\s*(?:rs\.?|rupees?|രൂപ)?\s*under\b",
        r"under \1",
        message
    )

    return " ".join(
        message.split()
    )

PY

python - <<'PY'
from pathlib import Path
import hashlib
import re

base = Path("templates/base.html")
text = base.read_text()

if "</head>" not in text or "</body>" not in text:

    raise SystemExit(
        "Base template structure not recognised."
    )

css = Path("static/css/assistant-v2.css")
js = Path("static/js/assistant-v2.js")

cv = hashlib.sha256(
    css.read_bytes()
).hexdigest()[:12]

jv = hashlib.sha256(
    js.read_bytes()
).hexdigest()[:12]

text = re.sub(
    r'<link\b[^>]*assistant-v2\.css[^>]*>',
    "",
    text,
    flags=re.I | re.S
)

text = re.sub(
    r'<script\b[^>]*assistant-v2\.js[^>]*>'
    r'\s*</script>',
    "",
    text,
    flags=re.I | re.S
)

text = text.replace(
    "</head>",
    '<link rel="stylesheet" href="'
    "{% static 'css/assistant-v2.css' %}"
    f'?v={cv}">\n</head>',
    1
)

text = text.replace(
    "</body>",
    '<script defer src="'
    "{% static 'js/assistant-v2.js' %}"
    f'?v={jv}"></script>\n</body>',
    1
)

base.write_text(text)

print("Assistant V2 interface activated.")

PY

# Integrate language normalization only when the
# existing chat input assignment is recognised.

python - <<'PY'
from pathlib import Path
import ast

path = Path("assistant/views.py")

source = path.read_text()

tree = ast.parse(source)

if "normalize_shopping_language" in source:

    print("Language integration already present.")
    raise SystemExit(0)

candidates = []

for node in ast.walk(tree):

    if not isinstance(node, ast.Assign):
        continue

    if not any(
        isinstance(target, ast.Name)
        and target.id == "message"
        for target in node.targets
    ):
        continue

    value = ast.get_source_segment(
        source,
        node.value
    ) or ""

    if (
        ".get(" in value
        and (
            '"message"' in value
            or "'message'" in value
        )
    ):
        candidates.append(node)

if len(candidates) != 1:

    print(
        "Language module prepared, but existing "
        "chat input structure was not uniquely identified."
    )

    print(
        "Automatic backend integration skipped."
    )

    raise SystemExit(0)

node = candidates[0]

lines = source.splitlines(keepends=True)

indent = " " * node.col_offset

lines.insert(

    node.end_lineno,

    "\n"
    + indent
    + "from assistant.language import "
      "normalize_shopping_language\n"
    + indent
    + "if isinstance(message, str) "
      "and len(message) <= 500:\n"
    + indent
    + "    normalized = "
      "normalize_shopping_language(message)\n"
    + indent
    + "    if 0 < len(normalized) <= 500:\n"
    + indent
    + "        message = normalized\n"

)

updated = "".join(lines)

compile(updated, str(path), "exec")

path.write_text(updated)

print("Language normalization connected.")

PY

cat > assistant/test_language_v2.py <<'PY'
from django.test import SimpleTestCase

from assistant.language import (
    normalize_shopping_language
)


class AssistantLanguageTests(SimpleTestCase):

    def test_english(self):

        self.assertEqual(
            normalize_shopping_language(
                "Show Kurtis"
            ),
            "show kurtis"
        )

    def test_malayalam(self):

        self.assertEqual(
            normalize_shopping_language(
                "സാരി വേണം"
            ),
            "saree want"
        )

    def test_manglish(self):

        self.assertEqual(
            normalize_shopping_language(
                "kurti venam"
            ),
            "show kurtis"
        )

    def test_budget(self):

        self.assertEqual(
            normalize_shopping_language(
                "500 thazhe"
            ),
            "under 500"
        )

    def test_malayalam_digits(self):

        self.assertEqual(
            normalize_shopping_language(
                "൫൦൦ താഴെ"
            ),
            "under 500"
        )

    def test_order_status(self):

        self.assertEqual(
            normalize_shopping_language(
                "order evide"
            ),
            "order status"
        )

    def test_invalid_input(self):

        self.assertEqual(
            normalize_shopping_language(None),
            ""
        )

    def test_whitespace(self):

        self.assertEqual(
            normalize_shopping_language(
                "  Show    handbags  "
            ),
            "show handbags"
        )

PY

rollback() {

    echo "Verification failed. Restoring previous files."

    cp "$BACKUP/assistant/views.py" \
       assistant/views.py

    cp "$BACKUP/templates/base.html" \
       templates/base.html

    rm -f assistant/test_language_v2.py

    echo "Previous assistant integration restored."
    echo "Backup: $BACKUP"

}

if ! python manage.py check; then
    rollback
    exit 1
fi

if ! python manage.py test assistant.test_language_v2; then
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
echo "Checking existing assistant interface..."

find templates -iname '*assistant*'

echo ""
echo "========================================"
echo " EZY SMART SHOP"
echo " SHOPPING ASSISTANT V2 UPDATE COMPLETE"
echo "========================================"
echo ""
echo "Backup: $BACKUP"
echo "Refresh your existing website."
echo "No additional server started."
echo ""

