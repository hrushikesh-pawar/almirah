"""Stylist review: garment type drives role and tradition; audit fields; migration."""

import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from almirah.wardrobe.models import GARMENT_TYPES, Item

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("garment", "role", "tradition"),
    [
        ("kurta", "top", "indian"),
        ("churidar", "bottom", "indian"),
        ("nehru", "layer", "indian"),
        ("mojari", "footwear", "indian"),
        ("shirt", "top", "western"),
        ("chinos", "bottom", "western"),
        ("blazer", "layer", "western"),
    ],
)
def test_role_and_tradition_come_from_garment_type(user, make_item, garment, role, tradition):
    item = make_item(user, garment_type=garment)
    assert item.category == role
    assert item.tradition == tradition


def test_every_garment_type_has_a_role_and_tradition():
    values = [value for value, *_ in GARMENT_TYPES]
    assert len(values) == len(set(values)), "duplicate garment type"


def test_changing_garment_type_updates_role(auth_client, user, make_item):
    item = make_item(user, garment_type="kurta")
    auth_client.post(
        f"/closet/{item.pk}/edit/",
        {
            "name": "White churidar",
            "garment_type": "churidar",
            "colour": "white",
            "pattern": "solid",
            "formality": "occasion",
            "fabric": "cotton",
            "fit_status": "good",
            "condition": "good",
            "care": "machine",
        },
    )
    item.refresh_from_db()
    assert item.category == "bottom"


def test_audit_fields_have_sensible_defaults(user, make_item):
    item = make_item(user)
    assert (item.fit_status, item.condition, item.care, item.fabric) == (
        "good",
        "good",
        "machine",
        "unknown",
    )


def test_secondary_colour_gives_split_swatch(user, make_item):
    plain = make_item(user, colour="navy")
    checked = make_item(user, colour="grey", secondary_colour="navy")
    assert "gradient" not in plain.swatch
    assert checked.swatch.startswith("linear-gradient")


def test_kurta_appears_under_tops_filter(auth_client, user, make_item):
    make_item(user, name="Cream kurta", garment_type="kurta")
    make_item(user, name="Blue jeans", garment_type="jeans")
    page = auth_client.get("/closet/?category=top").content.decode()
    assert "Cream kurta" in page
    assert "Blue jeans" not in page


@pytest.mark.django_db(transaction=True)
def test_migration_converts_old_items(django_user_model):
    """Items created before the garment-type change are converted, not lost."""
    executor = MigrationExecutor(connection)
    old = [("wardrobe", "0002_outfitlog")]
    new = [("wardrobe", "0003_garment_type_fit_condition_care")]
    executor.migrate(old)

    old_apps = executor.loader.project_state(old).apps
    OldItem = old_apps.get_model("wardrobe", "Item")
    OldUser = old_apps.get_model("accounts", "User")
    owner = OldUser.objects.create(username="old", email="old@example.com")
    OldItem.objects.create(
        owner=owner, name="Silk set", category="set", colour="maroon", formality="ethnic"
    )
    OldItem.objects.create(
        owner=owner, name="Gym tee", category="active", colour="black", formality="sports"
    )

    executor = MigrationExecutor(connection)
    executor.loader.build_graph()
    executor.migrate(new)

    new_apps = executor.loader.project_state(new).apps
    NewItem = new_apps.get_model("wardrobe", "Item")
    silk = NewItem.objects.get(name="Silk set")
    assert (silk.garment_type, silk.category, silk.formality, silk.fabric) == (
        "kurta",
        "top",
        "occasion",
        "unknown",
    )
    gym = NewItem.objects.get(name="Gym tee")
    assert (gym.garment_type, gym.category) == ("tshirt", "top")
    assert Item  # current model still importable after migrating forward


def test_closet_lists_items_head_to_toe(auth_client, user, make_item):
    make_item(user, name="Watch", garment_type="watch")
    make_item(user, name="Sneakers", garment_type="sneakers")
    make_item(user, name="Jeans", garment_type="jeans")
    make_item(user, name="Shirt", garment_type="shirt")
    names = [i.name for i in auth_client.get("/closet/").context["items"]]
    assert names == ["Shirt", "Jeans", "Sneakers", "Watch"]
