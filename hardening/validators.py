from pathlib import Path

from PIL import Image, UnidentifiedImageError
from django.core.exceptions import ValidationError


MAX_IMAGE_SIZE = 5 * 1024 * 1024

MAX_PIXELS = 20000000

ALLOWED_FORMATS = {
    'JPEG',
    'PNG',
    'WEBP'
}

ALLOWED_EXTENSIONS = {
    '.jpg',
    '.jpeg',
    '.png',
    '.webp'
}


def validate_store_image(file):

    if file.size > MAX_IMAGE_SIZE:

        raise ValidationError(
            'Image size must not exceed 5 MB.'
        )

    extension = Path(
        file.name
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise ValidationError(
            'Only JPEG, PNG and WebP images are allowed.'
        )

    try:

        file.seek(0)

        with Image.open(file) as image:

            if image.format not in ALLOWED_FORMATS:

                raise ValidationError(
                    'Unsupported image format.'
                )

            width, height = image.size

            if width * height > MAX_PIXELS:

                raise ValidationError(
                    'Image resolution is too large.'
                )

            image.verify()

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError
    ):

        raise ValidationError(
            'Invalid or damaged image.'
        )

    finally:

        file.seek(0)
