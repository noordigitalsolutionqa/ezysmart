import os
import sys
import json
import hashlib

from pathlib import Path
from collections import defaultdict
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)

import django
django.setup()

from products.models import Product

report = []
duplicates = defaultdict(list)

for product in Product.objects.all():

    result = {
        'id': product.pk,
        'sku': product.sku,
        'name': product.name,
        'category': product.category.name,
        'image': str(product.image),
        'issues': []
    }

    if not product.image:

        result['issues'].append('NO_IMAGE')

    else:

        try:

            with product.image.open('rb') as file:

                data = file.read()

            digest = hashlib.sha256(data).hexdigest()

            duplicates[digest].append(product.sku)

            with product.image.open('rb') as file:

                with Image.open(file) as image:

                    width, height = image.size

                    result['width'] = width
                    result['height'] = height
                    result['format'] = image.format

                    image.verify()

            if width < 500 or height < 500:

                result['issues'].append(
                    'LOW_RESOLUTION'
                )

        except FileNotFoundError:

            result['issues'].append(
                'FILE_MISSING'
            )

        except Exception as error:

            result['issues'].append(
                'INVALID_IMAGE'
            )

            result['error'] = str(error)

    report.append(result)

duplicate_skus = set()

for digest, skus in duplicates.items():

    if len(skus) > 1:

        duplicate_skus.update(skus)

for item in report:

    if item['sku'] in duplicate_skus:

        item['issues'].append(
            'DUPLICATE_IMAGE_REVIEW'
        )

output = ROOT / 'docs/product_image_audit.json'

output.write_text(
    json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    )
)

print('\nPRODUCT IMAGE AUDIT')
print('=' * 45)

print('Total products:', len(report))

for issue in [
    'NO_IMAGE',
    'FILE_MISSING',
    'INVALID_IMAGE',
    'LOW_RESOLUTION',
    'DUPLICATE_IMAGE_REVIEW'
]:

    count = sum(
        issue in item['issues']
        for item in report
    )

    print(issue, ':', count)

print('\nReport saved:', output)
