import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from almirah.wardrobe.models import Item
from tests.conftest import jpeg_upload

pytestmark = pytest.mark.django_db

FORM = {
    "name": "White kurta",
    "garment_type": "kurta",
    "colour": "white",
    "pattern": "solid",
    "formality": "occasion",
    "fabric": "cotton",
    "suits_summer": "on",
    "brand": "Fabindia",
    "price": "1499",
    "size": "40",
    "fit_status": "good",
    "condition": "new",
    "care": "machine",
}


def test_closet_requires_login(client):
    response = client.get("/closet/")
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_create_item_without_photo(auth_client, user):
    response = auth_client.post("/closet/add/", FORM)
    item = Item.objects.get()
    assert response.status_code == 302
    assert item.owner == user
    assert item.suits_summer and not item.suits_winter
    assert not item.photo


def test_create_item_with_photo_stores_compressed_webp(auth_client):
    auth_client.post("/closet/add/", {**FORM, "photo": jpeg_upload()})
    item = Item.objects.get()
    assert item.photo.name.startswith("items/")
    assert item.photo.name.endswith(".webp")
    assert item.photo.size < 200_000


def test_non_image_upload_is_rejected(auth_client):
    fake = SimpleUploadedFile("virus.jpg", b"not really an image", content_type="image/jpeg")
    response = auth_client.post("/closet/add/", {**FORM, "photo": fake})
    assert response.status_code == 200
    assert not Item.objects.exists()


def test_replacing_photo_deletes_old_file(auth_client):
    auth_client.post("/closet/add/", {**FORM, "photo": jpeg_upload()})
    item = Item.objects.get()
    old_path = item.photo.path

    auth_client.post(f"/closet/{item.pk}/edit/", {**FORM, "photo": jpeg_upload(800, 800)})
    item.refresh_from_db()
    assert item.photo.path != old_path
    assert not item.photo.storage.exists(old_path)


def test_deleting_item_deletes_photo_file(auth_client):
    auth_client.post("/closet/add/", {**FORM, "photo": jpeg_upload()})
    item = Item.objects.get()
    storage, name = item.photo.storage, item.photo.name

    auth_client.post(f"/closet/{item.pk}/delete/")
    assert not Item.objects.exists()
    assert not storage.exists(name)


def test_retire_hides_item_from_closet(auth_client, user, make_item):
    item = make_item(user)
    auth_client.post(f"/closet/{item.pk}/retire/")
    item.refresh_from_db()
    assert item.retired
    assert list(auth_client.get("/closet/").context["items"]) == []
    assert list(auth_client.get("/closet/?show=retired").context["items"]) == [item]


def test_category_filter(auth_client, user, make_item):
    make_item(user, name="Blue jeans", garment_type="jeans")
    make_item(user, name="Black tee", garment_type="tshirt")
    page = auth_client.get("/closet/?category=bottom").content.decode()
    assert "Blue jeans" in page
    assert "Black tee" not in page
