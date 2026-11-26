import sqlite3
import tarfile
import hashlib
import os

from pathlib import Path
from datetime import datetime

root = Path.cwd()

os.umask(0o077)

stamp = datetime.now().strftime('%Y%m%d-%H%M%S')

destination = root / 'backups' / f'phase21-{stamp}'
destination.mkdir(parents=True, exist_ok=False)

database = destination / 'db.sqlite3'

with sqlite3.connect(root / 'db.sqlite3') as source:
    with sqlite3.connect(database) as target:
        source.backup(target)

        result = target.execute(
            'PRAGMA integrity_check'
        ).fetchone()[0]

        if result != 'ok':
            raise RuntimeError('Database integrity check failed.')

excluded = {
    'venv',
    'backups',
    '.git',
    '__pycache__',
    'staticfiles',
    'db.sqlite3',
    'db.sqlite3-wal',
    'db.sqlite3-shm'
}

archive = destination / 'project.tar.gz'

def include(info):

    if any(
        part in excluded
        for part in Path(info.name).parts
    ):
        return None

    return info

with tarfile.open(archive, 'w:gz') as tar:

    for item in root.iterdir():

        if item.name not in excluded:

            tar.add(
                item,
                arcname=item.name,
                filter=include
            )

for item in [database, archive]:

    digest = hashlib.sha256()

    with item.open('rb') as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b''
        ):
            digest.update(chunk)

    checksum = item.with_suffix(
        item.suffix + '.sha256'
    )

    checksum.write_text(
        digest.hexdigest() + '\n'
    )

print('SUCCESS: Recovery backup created.')
print('Database integrity:', result)
print('Backup location:', destination)
