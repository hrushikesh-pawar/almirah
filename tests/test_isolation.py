"""Multi-user safety: nobody can see or change another user's wardrobe.

These are the most important tests in the project. A public app that leaks one
user's data to another is broken, however good the rest is.
"""

import pytest

pytestmark = pytest.mark.django_db


def test_closet_lists_only_own_items(auth_client, user, other_user, make_item):
    make_item(user, name="My shirt")
    make_item(other_user, name="Ravi's sherwani")
    page = auth_client.get("/closet/").content.decode()
    assert "My shirt" in page
    assert "Ravi" not in page


@pytest.mark.parametrize("suffix", ["", "edit/", "delete/"])
def test_cannot_view_other_users_item_pages(auth_client, other_user, make_item, suffix):
    theirs = make_item(other_user)
    assert auth_client.get(f"/closet/{theirs.pk}/{suffix}").status_code == 404


@pytest.mark.parametrize("suffix", ["edit/", "delete/", "retire/"])
def test_cannot_change_other_users_item(auth_client, other_user, make_item, suffix):
    theirs = make_item(other_user, name="Original")
    response = auth_client.post(
        f"/closet/{theirs.pk}/{suffix}",
        {"name": "Hacked", "garment_type": "shirt", "colour": "red", "formality": "casual"},
    )
    assert response.status_code == 404
    theirs.refresh_from_db()
    assert theirs.name == "Original"
    assert not theirs.retired


# ---------- Outfit logs ----------


def test_cannot_log_outfit_with_other_users_item(auth_client, other_user, make_item):
    """A forged POST with someone else's item id must fail validation."""
    from almirah.wardrobe.models import OutfitLog

    theirs = make_item(other_user)
    response = auth_client.post(
        "/log/new/", {"date": "2026-11-27", "items": [theirs.pk], "occasion": "college"}
    )
    assert response.status_code == 200
    assert not OutfitLog.objects.exists()


def test_log_form_offers_only_own_items(auth_client, user, other_user, make_item):
    make_item(user, name="My shirt")
    make_item(other_user, name="Ravi's sherwani")
    page = auth_client.get("/log/new/").content.decode()
    assert "My shirt" in page
    assert "Ravi" not in page


@pytest.mark.parametrize("suffix", ["edit/", "delete/"])
def test_cannot_touch_other_users_log(auth_client, other_user, make_item, suffix):
    from almirah.wardrobe.models import OutfitLog

    theirs = OutfitLog.objects.create(owner=other_user, occasion="wedding")
    assert auth_client.get(f"/log/{theirs.pk}/{suffix}").status_code == 404
    assert auth_client.post(f"/log/{theirs.pk}/{suffix}", {}).status_code == 404
    assert OutfitLog.objects.filter(pk=theirs.pk, occasion="wedding").exists()


def test_history_and_today_show_only_own_logs(auth_client, user, other_user, make_item):
    from almirah.wardrobe.models import OutfitLog

    OutfitLog.objects.create(owner=other_user, notes="Ravi's secret").items.add(
        make_item(other_user)
    )
    for url in ("/today/", "/history/"):
        assert "Ravi" not in auth_client.get(url).content.decode()
