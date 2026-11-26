from pathlib import Path
from PIL import Image

root = Path("media/fashion_library")

total = 0

print("EZY PROFESSIONAL FASHION LIBRARY")
print("=" * 50)

for folder in sorted(root.iterdir()):

    if not folder.is_dir():
        continue

    count = 0

    for file in folder.iterdir():

        if not file.is_file():
            continue

        try:

            with Image.open(file) as image:
                image.verify()

            count += 1

        except Exception:
            print("INVALID:", file)

    total += count

    print(f"{folder.name:22} {count} images")

print("=" * 50)
print("Total valid photographs:", total)
