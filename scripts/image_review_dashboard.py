import os
import sys
import json
import html

from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parent.parent

os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

import django
django.setup()

from products.models import Product

SOURCE = ROOT / "docs/image_sourcing/candidates.json"

OUTPUT = ROOT / "docs/image_sourcing/approved.json"

def load_json(path):

    if path.exists():
        return json.loads(path.read_text())

    return {}

def escape(value):

    return html.escape(str(value or ""), quote=True)

class Dashboard(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path != "/":
            self.send_error(404)
            return

        records = load_json(SOURCE)
        approved = load_json(OUTPUT)

        cards = []

        for key, record in records.items():

            if key in approved:
                continue

            candidates = []

            for index, item in enumerate(
                record.get("candidates", [])
            ):

                image = escape(
                    item.get("thumbnail")
                    or item.get("url")
                )

                source = escape(
                    item.get("source_page")
                )

                license_url = escape(
                    item.get("license_url")
                )

                candidates.append(f"""
                <div class="candidate">

                    <img src="{image}"
                         loading="lazy"
                         referrerpolicy="no-referrer">

                    <p>{escape(item.get('title'))}</p>

                    <small>
                    Creator: {escape(item.get('creator'))}
                    </small>

                    <p>
                    Licence: {escape(item.get('license'))}
                    </p>

                    <a href="{source}"
                       target="_blank"
                       rel="noopener noreferrer">
                       Original Source
                    </a>

                    <a href="{license_url}"
                       target="_blank"
                       rel="noopener noreferrer">
                       Licence
                    </a>

                    <form method="post">

                        <input type="hidden"
                               name="product"
                               value="{escape(key)}">

                        <input type="hidden"
                               name="candidate"
                               value="{index}">

                        <label>
                        <input type="checkbox"
                               name="confirmed"
                               value="yes"
                               required>
                        Correct image and licence verified
                        </label>

                        <button type="submit">
                            Approve Image
                        </button>

                    </form>

                </div>
                """)

            cards.append(f"""
            <section class="product">

                <h2>{escape(record.get('name'))}</h2>

                <p>
                {escape(record.get('sku'))}
                ·
                {escape(record.get('category'))}
                </p>

                <div class="grid">

                {''.join(candidates)
                or '<p>No suitable candidates found.</p>'}

                </div>

            </section>
            """)

        page = f"""
        <!DOCTYPE html>
        <html>
        <head>

        <meta charset="UTF-8">

        <meta name="viewport"
              content="width=device-width,initial-scale=1">

        <title>EZY Image Studio</title>

        <style>

        * {{box-sizing:border-box}}

        body {{
            margin:0;
            background:#FAF8F9;
            font-family:Arial,sans-serif;
            color:#211E1C;
        }}

        header {{
            background:#211E1C;
            color:white;
            padding:24px;
        }}

        main {{
            max-width:1200px;
            margin:auto;
            padding:15px;
        }}

        .product {{
            background:white;
            border-radius:18px;
            padding:18px;
            margin-bottom:20px;
        }}

        .grid {{
            display:grid;
            grid-template-columns:
            repeat(auto-fit,minmax(140px,1fr));
            gap:12px;
        }}

        .candidate {{
            border:1px solid #EEE8EC;
            padding:10px;
            border-radius:12px;
            overflow-wrap:anywhere;
        }}

        img {{
            width:100%;
            aspect-ratio:4/5;
            object-fit:contain;
            background:#F5EFF2;
            border-radius:10px;
        }}

        button {{
            width:100%;
            padding:12px;
            border:0;
            background:#C92D58;
            color:white;
            border-radius:10px;
            margin-top:10px;
            font-weight:bold;
        }}

        label {{
            display:block;
            font-size:12px;
            margin-top:12px;
        }}

        a {{
            display:block;
            color:#C92D58;
            font-size:12px;
            margin:8px 0;
        }}

        </style>
        </head>

        <body>

        <header>
            <h1>EZY Image Studio</h1>
            <p>Products searched: {len(records)}</p>
            <p>Approved: {len(approved)}</p>
        </header>

        <main>
        {''.join(cards)}
        </main>

        </body>
        </html>
        """

        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(page.encode())

    def do_POST(self):

        from urllib.parse import parse_qs

        if self.path != "/":
            self.send_error(404)
            return

        if self.headers.get("Origin") != \
                "http://127.0.0.1:8081":

            self.send_error(403)
            return

        length = int(
            self.headers.get("Content-Length", 0)
        )

        if not 0 < length <= 4096:
            self.send_error(400)
            return

        data = parse_qs(
            self.rfile.read(length).decode()
        )

        try:

            key = data["product"][0]
            index = int(data["candidate"][0])

            if index < 0:
                raise ValueError()

            if data["confirmed"][0] != "yes":
                raise ValueError()

            records = load_json(SOURCE)
            approved = load_json(OUTPUT)

            record = records[key]
            candidate = record["candidates"][index]

            approved[key] = {
                "id": record["id"],
                "sku": record["sku"],
                "name": record["name"],
                "image": candidate
            }

            temporary = OUTPUT.with_suffix(".tmp")

            temporary.write_text(
                json.dumps(
                    approved,
                    indent=2,
                    ensure_ascii=False
                )
            )

            temporary.replace(OUTPUT)

        except (KeyError, ValueError, IndexError):

            self.send_error(400)
            return

        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

print("EZY Image Studio")
print("Open http://127.0.0.1:8081/")

HTTPServer(
    ("127.0.0.1", 8081),
    Dashboard
).serve_forever()
