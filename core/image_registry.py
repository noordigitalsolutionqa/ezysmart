import json

from pathlib import Path
from django.conf import settings


def load_image_registry():

    path = (
        Path(settings.BASE_DIR)
        / "docs/image_sourcing/applied.json"
    )

    if not path.exists():
        return {}

    try:

        data = json.loads(path.read_text())

        return data if isinstance(data, dict) else {}

    except (OSError, ValueError):

        return {}


def is_approved_image(product, registry=None):

    if registry is None:
        registry = load_image_registry()

    record = registry.get(str(product.pk))

    if not isinstance(record, dict):
        return False

    if not product.image:
        return False

    if record.get("sku") != product.sku:
        return False

    if record.get("name") != product.name:
        return False

    if record.get("new_image") != str(product.image):
        return False

    try:

        return product.image.storage.exists(
            product.image.name
        )

    except OSError:

        return False
