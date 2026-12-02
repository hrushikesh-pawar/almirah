from io import BytesIO

from PIL import Image

from almirah.wardrobe.images import MAX_SIDE_PX, compress_photo
from tests.conftest import jpeg_upload


def _open(content_file):
    return Image.open(BytesIO(content_file.read()))


def test_photo_is_resized_to_webp():
    result = compress_photo(jpeg_upload(3000, 2000))
    img = _open(result)
    assert img.format == "WEBP"
    assert max(img.size) == MAX_SIDE_PX
    assert img.size == (1000, 667)  # aspect ratio kept


def test_photo_metadata_is_stripped():
    img = _open(compress_photo(jpeg_upload()))
    assert len(img.getexif()) == 0
    assert "exif" not in img.info


def test_phone_rotation_is_applied_before_stripping():
    # Orientation 6 = "rotate 90° clockwise to display". Without applying it, the
    # stored photo would appear sideways once the EXIF tag is removed.
    img = _open(compress_photo(jpeg_upload(300, 200, orientation=6)))
    assert img.size == (200, 300)


def test_small_photos_are_not_upscaled():
    img = _open(compress_photo(jpeg_upload(400, 300)))
    assert img.size == (400, 300)


def test_file_name_is_random_and_reveals_nothing():
    a = compress_photo(jpeg_upload(name="asha-home-selfie.jpg"))
    b = compress_photo(jpeg_upload(name="asha-home-selfie.jpg"))
    assert a.name != b.name
    assert "asha" not in a.name
    assert a.name.endswith(".webp")
