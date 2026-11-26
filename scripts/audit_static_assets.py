from pathlib import Path
import gzip
import json

results = []

for folder in ("css", "js"):

    root = Path("static") / folder

    for path in root.rglob("*"):

        if not path.is_file():
            continue

        if path.suffix not in {
            ".css",
            ".js"
        }:
            continue

        data = path.read_bytes()

        compressed = gzip.compress(data)

        results.append({

            "file": str(path),

            "original_bytes": len(data),

            "gzip_bytes": len(compressed),

            "reduction_percent": round(

                (
                    1 - len(compressed) / len(data)
                ) * 100,

                2

            ) if data else 0,

        })

results.sort(

    key=lambda item: item["original_bytes"],

    reverse=True

)

original = sum(
    item["original_bytes"]
    for item in results
)

compressed = sum(
    item["gzip_bytes"]
    for item in results
)

report = {

    "total_files": len(results),

    "original_kb": round(
        original / 1024,
        2
    ),

    "gzip_kb": round(
        compressed / 1024,
        2
    ),

    "assets": results,

}

path = Path(
    "docs/performance/static_assets.json"
)

path.write_text(
    json.dumps(
        report,
        indent=2
    )
)

print("\nSTATIC ASSET REPORT")

print("Files:", len(results))

print(
    "Original size:",
    report["original_kb"],
    "KB"
)

print(
    "Estimated GZIP size:",
    report["gzip_kb"],
    "KB"
)

print("\nLargest assets:")

for item in results[:10]:

    print(

        round(
            item["original_bytes"] / 1024,
            2
        ),

        "KB",

        item["file"]

    )

print("\nReport:", path)

