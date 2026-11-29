from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from almirah.wardrobe.models import Item

PASSWORD = "a-long-Passphrase-42"


@pytest.fixture(autouse=True)
def _media_in_tmp(settings, tmp_path):
    """Uploaded files go to a throwaway folder, never the real media/ directory."""
    settings.MEDIA_ROOT = tmp_path / "media"
    # Real password hashing is deliberately slow; tests don't need that protection.
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user("asha", "asha@example.com", PASSWORD)


@pytest.fixture
def other_user(django_user_model):
    return django_user_model.objects.create_user("ravi", "ravi@example.com", PASSWORD)


@pytest.fixture
def auth_client(client, user):
    client.force_login(user)
    return client


@pytest.fixture
def make_item():
    def _make(owner, **fields):
        defaults = {"name": "Navy linen shirt", "garment_type": "shirt", "colour": "navy"}
        return Item.objects.create(owner=owner, **{**defaults, **fields})

    return _make


def jpeg_upload(width=3000, height=2000, *, orientation=None, name="photo.jpg"):
    """A real JPEG with camera-style EXIF metadata (make, GPS-like data, rotation)."""
    img = Image.new("RGB", (width, height), (120, 60, 30))
    exif = Image.Exif()
    exif[0x010F] = "TestPhone"  # Make
    exif[0x0110] = "TestPhone 12"  # Model
    if orientation:
        exif[0x0112] = orientation
    buffer = BytesIO()
    img.save(buffer, format="JPEG", exif=exif.tobytes())
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")
