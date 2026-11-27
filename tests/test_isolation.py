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
        {"name": "Hacked", "category": "top", "colour": "red", "formality": "casual"},
    )
    assert response.status_code == 404
    theirs.refresh_from_db()
    assert theirs.name == "Original"
    assert not theirs.retired
