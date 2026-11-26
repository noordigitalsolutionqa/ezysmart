from pathlib import Path
from PIL import Image
import json

root = Path("media")

extensions = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

results = []
total_bytes = 0

for path in root.rglob("*"):

    if not path.is_file():
        continue

    if path.suffix.lower() not in extensions:
        continue

    size = path.stat().st_size

    total_bytes += size

    try:

        with Image.open(path) as image:

            width, height = image.size

            warnings = []

            if size > 500 * 1024:

                warnings.append(
                    "LARGE_FILE"
                )

            if max(width, height) > 2000:

                warnings.append(
                    "OVERSIZED_DIMENSIONS"
                )

            if width * height > 20_000_000:

                warnings.append(
                    "EXCESSIVE_PIXEL_COUNT"
                )

            results.append({

                "file": str(path),

                "width": width,

                "height": height,

                "size_kb": round(
                    size / 1024,
                    2
                ),

                "warnings": warnings,

            })

    except Exception as error:

        results.append({

            "file": str(path),

            "size_kb": round(
                size / 1024,
                2
            ),

            "warnings": [
                "UNREADABLE_IMAGE"
            ],

            "error": str(error),

        })

results.sort(
    key=lambda item: item["size_kb"],
    reverse=True
)

report = {

    "total_images": len(results),

    "total_size_mb": round(
        total_bytes / 1024 / 1024,
        2
    ),

    "images_with_warnings": sum(
        bool(item["warnings"])
        for item in results
    ),

    "images": results,

}

destination = Path(
    "docs/performance/image_report.json"
)

destination.parent.mkdir(
    parents=True,
    exist_ok=True
)

destination.write_text(
    json.dumps(
        report,
        indent=2
    )
)

print("\nIMAGE PERFORMANCE REPORT")
print("-" * 45)

print(
    "Total images:",
    report["total_images"]
)

print(
    "Total storage:",
    report["total_size_mb"],
    "MB"
)

print(
    "Images requiring review:",
    report["images_with_warnings"]
)

print("\nLargest images:")

for item in results[:10]:

    print(
        item["size_kb"],
        "KB",
        item["file"]
    )

print("\nReport:", destination)

