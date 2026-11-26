from pathlib import Path
from PIL import Image, ImageOps
import json
import hashlib

source = Path("media/products")

destination = Path(
    "backups/optimized-image-preview"
)

destination.mkdir(
    parents=True,
    exist_ok=True
)

report = []

for path in source.rglob("*"):

    if not path.is_file():
        continue

    if path.suffix.lower() not in {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    }:
        continue

    if path.stat().st_size < 300 * 1024:
        continue

    try:

        with Image.open(path) as image:

            if image.width * image.height > 20_000_000:

                print("Skipped excessive pixels:", path)
                continue

            if getattr(image, "is_animated", False):

                print("Skipped animated image:", path)
                continue

            image = ImageOps.exif_transpose(image)

            image.thumbnail(
                (1200, 1500),
                Image.Resampling.LANCZOS
            )

            # Preserve transparency where necessary.
            if (
                image.mode in ("RGBA", "LA")
                or "transparency" in image.info
            ):

                print("Skipped transparent image:", path)
                continue

            image = image.convert("RGB")

            identifier = hashlib.sha256(
                str(path).encode()
            ).hexdigest()[:16]

            target = destination / (
                identifier + ".jpg"
            )

            image.save(

                target,

                format="JPEG",

                quality=85,

                optimize=True,

                progressive=True

            )

            original = path.stat().st_size

            optimized = target.stat().st_size

            if optimized >= original:

                target.unlink()
                continue

            saved = original - optimized

            report.append({

                "original": str(path),

                "preview": str(target),

                "original_bytes": original,

                "optimized_bytes": optimized,

                "saved_bytes": saved,

                "reduction_percent": round(
                    saved / original * 100,
                    2
                ),

            })

    except Exception as error:

        print(
            "Skipped:",
            path,
            error
        )

output = Path(
    "docs/performance/optimization_preview.json"
)

output.write_text(
    json.dumps(
        report,
        indent=2
    )
)

saved_bytes = sum(
    item["saved_bytes"]
    for item in report
)

print("\nIMAGE OPTIMISATION PREVIEW")

print(
    "Optimized preview images:",
    len(report)
)

print(
    "Potential savings:",
    round(saved_bytes / 1024 / 1024, 2),
    "MB"
)

print(
    "Original product images remain unchanged."
)

print(
    "Preview directory:",
    destination
)

print(
    "Report:",
    output
)

