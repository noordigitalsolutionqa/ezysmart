from pathlib import Path
from urllib.parse import quote
from django.conf import settings


def fashion_banners(request):

    match = request.resolver_match

    if not match or match.view_name != "home":
        return {}

    folder = (
        Path(settings.MEDIA_ROOT)
        / "fashion_library/banners"
    )

    banners = []

    if folder.exists():

        for path in sorted(folder.iterdir()):

            if not path.is_file():
                continue

            if path.suffix.lower() not in {
                ".jpg", ".jpeg", ".png", ".webp"
            }:
                continue

            banners.append({
                "image": (
                    settings.MEDIA_URL.rstrip("/")
                    + "/fashion_library/banners/"
                    + quote(path.name)
                )
            })

    return {
        "fashion_banners": banners[:5]
    }
