from datetime import timedelta

import pytest
from django.utils import timezone

from almirah.wardrobe.models import OutfitLog

pytestmark = pytest.mark.django_db


def log_data(*items, **extra):
    return {
        "date": timezone.localdate().isoformat(),
        "items": [i.pk for i in items],
        "occasion": "college",
        **extra,
    }


def test_log_outfit(auth_client, user, make_item):
    shirt, jeans = make_item(user), make_item(user, name="Blue jeans", garment_type="jeans")
    response = auth_client.post(
        "/log/new/", log_data(shirt, jeans, weather="humid", rating="4", notes="Comfy")
    )
    assert response.status_code == 302
    log = OutfitLog.objects.get()
    assert log.owner == user
    assert set(log.items.all()) == {shirt, jeans}
    assert (log.weather, log.rating, log.notes) == ("humid", 4, "Comfy")


def test_minimal_log_needs_only_items(auth_client, user, make_item):
    """The 60-second goal: weather, rating and notes are all optional."""
    auth_client.post("/log/new/", log_data(make_item(user)))
    log = OutfitLog.objects.get()
    assert log.weather == "" and log.rating is None


def test_log_requires_at_least_one_item(auth_client, user, make_item):
    make_item(user)
    response = auth_client.post("/log/new/", log_data())
    assert response.status_code == 200
    assert "at least one item" in response.content.decode()
    assert not OutfitLog.objects.exists()


def test_future_date_is_rejected(auth_client, user, make_item):
    tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
    auth_client.post("/log/new/", log_data(make_item(user), date=tomorrow))
    assert not OutfitLog.objects.exists()


def test_backfill_past_date(auth_client, user, make_item):
    past = timezone.localdate() - timedelta(days=3)
    auth_client.post("/log/new/", log_data(make_item(user), date=past.isoformat()))
    assert OutfitLog.objects.get().date == past


def test_impossible_date_in_url_does_not_crash(auth_client, user, make_item):
    make_item(user)
    assert auth_client.get("/log/new/?date=2026-13-45").status_code == 200


def test_retired_items_not_offered_for_new_logs(auth_client, user, make_item):
    make_item(user, name="Old torn tee", retired=True)
    assert "Old torn tee" not in auth_client.get("/log/new/").content.decode()


def test_editing_old_log_keeps_its_retired_item(auth_client, user, make_item):
    item = make_item(user, name="Old torn tee")
    log = OutfitLog.objects.create(owner=user, occasion="home")
    log.items.add(item)
    item.retired = True
    item.save()
    response = auth_client.post(f"/log/{log.pk}/edit/", log_data(item, occasion="outing"))
    assert response.status_code == 302
    log.refresh_from_db()
    assert log.occasion == "outing"


def test_occasion_defaults_to_last_used(auth_client, user, make_item):
    item = make_item(user)
    OutfitLog.objects.create(owner=user, occasion="gym").items.add(item)
    form = auth_client.get("/log/new/").context["form"]
    assert form.initial["occasion"] == "gym"


def test_item_detail_shows_wear_count(auth_client, user, make_item):
    item = make_item(user)
    for days in (0, 2):
        log = OutfitLog.objects.create(owner=user, date=timezone.localdate() - timedelta(days=days))
        log.items.add(item)
    response = auth_client.get(f"/closet/{item.pk}/")
    assert response.context["times_worn"] == 2
    assert response.context["last_worn"] == timezone.localdate()


def test_today_page_shows_streak(auth_client, user, make_item):
    item = make_item(user)
    for days in (0, 1):
        log = OutfitLog.objects.create(owner=user, date=timezone.localdate() - timedelta(days=days))
        log.items.add(item)
    assert auth_client.get("/today/").context["streak"] == 2


def test_delete_log_keeps_items(auth_client, user, make_item):
    item = make_item(user)
    log = OutfitLog.objects.create(owner=user)
    log.items.add(item)
    auth_client.post(f"/log/{log.pk}/delete/")
    assert not OutfitLog.objects.exists()
    item.refresh_from_db()  # still exists
