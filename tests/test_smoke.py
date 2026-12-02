import pytest
from django.core.management import CommandError, call_command

from almirah.wardrobe.models import Item, OutfitLog


def test_landing_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Almirah" in response.content


def test_login_page_loads(client):
    assert client.get("/accounts/login/").status_code == 200


def test_seed_demo_refuses_without_debug(settings, db):
    settings.DEBUG = False
    with pytest.raises(CommandError):
        call_command("seed_demo")


def test_seed_demo_creates_data(settings, db):
    settings.DEBUG = True
    call_command("seed_demo")
    call_command("seed_demo")  # running twice resets instead of duplicating
    assert Item.objects.count() == 17
    assert OutfitLog.objects.count() == 12
