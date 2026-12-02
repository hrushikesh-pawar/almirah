"""Photo processing: every upload is re-encoded before it is stored.

See docs/decisions/0003-compress-photos-on-upload.md.
"""

import uuid
from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_SIDE_PX = 1000
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
WEBP_QUALITY = 80


def compress_photo(uploaded) -> ContentFile:
    """Return a resized WebP copy of `uploaded` with all metadata (EXIF, GPS) removed.

    Raises PIL.UnidentifiedImageError if the file is not an image.
    """
    uploaded.seek(0)
    with Image.open(uploaded) as img:
        img = ImageOps.exif_transpose(img)  # phones store rotation in EXIF; apply it first
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        img.thumbnail((MAX_SIDE_PX, MAX_SIDE_PX), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        # No `exif=` argument, so nothing from the original's metadata is written.
        img.save(buffer, format="WEBP", quality=WEBP_QUALITY, method=4)
    return ContentFile(buffer.getvalue(), name=f"{uuid.uuid4().hex}.webp")
