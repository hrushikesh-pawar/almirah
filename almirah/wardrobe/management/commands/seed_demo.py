"""Create a demo account with a realistic closet and two weeks of outfit logs.

Local development only: refuses to run when DEBUG is off.
    python manage.py seed_demo
"""

import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from almirah.wardrobe.models import Item, OutfitLog

DEMO_USERNAME = "demo"
DEMO_PASSWORD = "demo-wardrobe-2026"  # dev-only account on a local SQLite database

CLOSET = [
    # name, garment type, colour, pattern, formality, fabric, price, extra fields
    ("White Oxford shirt", "shirt", "white", "solid", "smart", "cotton", 1499, {}),
    ("Navy linen shirt", "shirt", "navy", "solid", "smart", "linen", 1899, {}),
    ("Olive polo", "polo", "olive", "solid", "casual", "cotton", 899, {}),
    ("Black crew tee", "tshirt", "black", "solid", "casual", "cotton", 499, {}),
    (
        "Grey checked shirt",
        "shirt",
        "grey",
        "checked",
        "casual",
        "cotton",
        1199,
        {"secondary_colour": "navy"},
    ),
    ("Cream cotton kurta", "kurta", "cream", "textured", "casual", "cotton", 1299, {}),
    (
        "Maroon festive kurta",
        "kurta",
        "maroon",
        "textured",
        "occasion",
        "silk",
        3499,
        {"care": "dry_clean", "secondary_colour": "yellow"},
    ),
    ("White kurta pyjama", "pyjama", "white", "solid", "casual", "cotton", 699, {}),
    ("Dark blue jeans", "jeans", "navy", "solid", "casual", "denim", 2199, {}),
    (
        "Beige chinos",
        "chinos",
        "beige",
        "solid",
        "smart",
        "cotton",
        1799,
        {"fit_status": "alterable", "fit_notes": "Hem 2 cm too long"},
    ),
    ("Grey trackpants", "trackpants", "grey", "solid", "sports", "polyester", 799, {}),
    ("Navy blazer", "blazer", "navy", "solid", "formal", "wool", 5999, {"care": "dry_clean"}),
    ("Black hoodie", "hoodie", "black", "solid", "casual", "blend", 1299, {}),
    ("White sneakers", "sneakers", "white", "solid", "casual", "leather", 2999, {}),
    ("Brown loafers", "loafers", "brown", "solid", "smart", "leather", 3299, {}),
    ("Kolhapuri chappals", "kolhapuri", "brown", "textured", "casual", "leather", 999, {}),
    ("Steel watch", "watch", "grey", "solid", "smart", "other", 2499, {}),
]

OUTFITS = [
    (["Navy linen shirt", "Beige chinos", "Brown loafers"], "college", "humid", 5),
    (["Black crew tee", "Dark blue jeans", "White sneakers"], "college", "hot", 4),
    (["Olive polo", "Dark blue jeans", "White sneakers"], "outing", "pleasant", 4),
    (["Grey checked shirt", "Beige chinos", "White sneakers"], "college", "rainy", 3),
    (["Black crew tee", "Grey trackpants", "White sneakers"], "gym", "hot", None),
    (["White Oxford shirt", "Beige chinos", "Navy blazer", "Brown loafers"], "interview", "", 5),
    (["Cream cotton kurta", "White kurta pyjama", "Kolhapuri chappals"], "festival", "pleasant", 5),
]


class Command(BaseCommand):
    help = "Create (or reset) a local demo account with sample clothes and outfit logs."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo only runs with DJANGO_DEBUG=True.")

        User = get_user_model()
        User.objects.filter(username=DEMO_USERNAME).delete()
        user = User.objects.create_user(DEMO_USERNAME, "demo@example.com", DEMO_PASSWORD)

        items = {}
        for name, garment, colour, pattern, formality, fabric, price, extra in CLOSET:
            items[name] = Item.objects.create(
                owner=user,
                name=name,
                garment_type=garment,
                colour=colour,
                pattern=pattern,
                formality=formality,
                fabric=fabric,
                price=price,
                suits_winter=fabric not in {"linen"},
                suits_summer=fabric not in {"wool"},
                **extra,
            )

        rng = random.Random(42)  # same demo data every run
        today = timezone.localdate()
        for days_ago in range(13, -1, -1):
            if days_ago in (9, 0):  # a missed day, and today left for you to log
                continue
            names, occasion, weather, rating = rng.choice(OUTFITS)
            log = OutfitLog.objects.create(
                owner=user,
                date=today - timedelta(days=days_ago),
                occasion=occasion,
                weather=weather,
                rating=rating,
            )
            log.items.set(items[n] for n in names)

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo account ready: username '{DEMO_USERNAME}', "
                f"password in {__name__.replace('.', '/')}.py"
            )
        )
