import os
import sys
import shutil
import subprocess

from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent

os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'config.settings'
)

import django
django.setup()

from django.test import Client
from django.test.utils import setup_test_environment
from django.urls import reverse
from django.template.loader import get_template

setup_test_environment()

client = Client(HTTP_HOST='localhost')

url = reverse('products:list')

response = client.get(url)

if response.status_code != 200:
    raise SystemExit(
        f'Catalogue returned HTTP {response.status_code}'
    )

source = ROOT / 'templates/products/premium_list.html'

if not source.is_file():
    raise SystemExit('Premium catalogue source missing.')

get_template('products/premium_list.html')

if b'ezy-catalogue' in response.content:
    print('SUCCESS: Premium catalogue already active.')
    raise SystemExit(0)

target = None

for template in response.templates:

    name = template.name or ''

    if name.startswith('products/'):

        candidate = Path(template.origin.name).resolve()

        if (
            candidate.is_file()
            and candidate.is_relative_to(ROOT / 'templates')
            and candidate != source
        ):

            target = candidate
            break

if target is None:
    raise SystemExit(
        'Catalogue template could not be identified safely.'
    )

print('Actual catalogue template:', target)

backup_dir = ROOT / 'backups' / (
    'catalogue-repair-'
    + datetime.now().strftime('%Y%m%d-%H%M%S-%f')
)

backup_dir.mkdir(parents=True)

backup = backup_dir / target.name

shutil.copy2(target, backup)

print('Backup created:', backup)

verification = """
from django.test import Client
from django.urls import reverse

client = Client(HTTP_HOST='localhost')

response = client.get(reverse('products:list'))

print('HTTP status:', response.status_code)

assert response.status_code == 200, 'HTTP failure'

assert b'ezy-catalogue' in response.content, (
    'Premium catalogue marker missing'
)

assert b'ezy-grid' in response.content, (
    'Product grid marker missing'
)

print('PASS: Premium catalogue rendered successfully.')
"""

try:

    shutil.copyfile(source, target)

    result = subprocess.run(
        [
            sys.executable,
            'manage.py',
            'shell',
            '-c',
            verification
        ],
        cwd=ROOT
    )

    if result.returncode != 0:
        raise RuntimeError('Catalogue verification failed.')

except BaseException:

    shutil.copy2(backup, target)

    print('Original catalogue restored.')

    raise

print('\nSUCCESS: Premium catalogue activated.')
print('SUCCESS: Fresh-process verification passed.')
