from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.TextChoices):
    TOP = "top", "Top"
    BOTTOM = "bottom", "Bottom"
    SET = "set", "Set / one-piece"
    LAYER = "layer", "Layer / outerwear"
    FOOTWEAR = "footwear", "Footwear"
    ACCESSORY = "accessory", "Accessory"
    ACTIVE = "active", "Activewear"


class Colour(models.TextChoices):
    BLACK = "black", "Black"
    WHITE = "white", "White"
    CREAM = "cream", "Cream / off-white"
    GREY = "grey", "Grey"
    NAVY = "navy", "Navy"
    BLUE = "blue", "Blue"
    SKY = "sky", "Light blue"
    GREEN = "green", "Green"
    OLIVE = "olive", "Olive"
    BEIGE = "beige", "Beige / khaki"
    BROWN = "brown", "Brown"
    MAROON = "maroon", "Maroon"
    RED = "red", "Red"
    PINK = "pink", "Pink"
    YELLOW = "yellow", "Yellow / mustard"
    ORANGE = "orange", "Orange / rust"
    PURPLE = "purple", "Purple"
    MULTI = "multi", "Multicolour"


# Swatch colours shown when an item has no photo.
COLOUR_HEX = {
    Colour.BLACK: "#1f1f1f",
    Colour.WHITE: "#e9e6e1",
    Colour.CREAM: "#d9ccb4",
    Colour.GREY: "#8a8a8a",
    Colour.NAVY: "#1f2f55",
    Colour.BLUE: "#2f62b0",
    Colour.SKY: "#7fb0dd",
    Colour.GREEN: "#2f7a4c",
    Colour.OLIVE: "#6b6b2e",
    Colour.BEIGE: "#bba57f",
    Colour.BROWN: "#6e4528",
    Colour.MAROON: "#6d1f2c",
    Colour.RED: "#c0392b",
    Colour.PINK: "#d98aa6",
    Colour.YELLOW: "#d4a72c",
    Colour.ORANGE: "#c8642e",
    Colour.PURPLE: "#6c4a9c",
    Colour.MULTI: "linear-gradient(135deg,#c0392b,#d4a72c,#2f7a4c,#2f62b0)",
}


# Light swatches need dark initials to stay readable.
LIGHT_COLOURS = {Colour.WHITE, Colour.CREAM, Colour.BEIGE, Colour.SKY, Colour.YELLOW, Colour.PINK}


class Pattern(models.TextChoices):
    SOLID = "solid", "Solid"
    STRIPED = "striped", "Striped"
    CHECKED = "checked", "Checked"
    PRINTED = "printed", "Printed"
    TEXTURED = "textured", "Textured / embroidered"


class Fabric(models.TextChoices):
    COTTON = "cotton", "Cotton"
    LINEN = "linen", "Linen"
    DENIM = "denim", "Denim"
    KHADI = "khadi", "Khadi"
    SILK = "silk", "Silk"
    WOOL = "wool", "Wool"
    POLYESTER = "polyester", "Polyester"
    BLEND = "blend", "Blend"
    LEATHER = "leather", "Leather"
    OTHER = "other", "Other"


class Formality(models.TextChoices):
    CASUAL = "casual", "Casual"
    SMART = "smart", "Smart casual"
    FORMAL = "formal", "Formal"
    ETHNIC = "ethnic", "Ethnic / festive"
    SPORTS = "sports", "Sports"


class Occasion(models.TextChoices):
    COLLEGE = "college", "College"
    WORK = "work", "Work / office"
    HOME = "home", "Home"
    GYM = "gym", "Gym / sport"
    OUTING = "outing", "Outing"
    TRAVEL = "travel", "Travel"
    FESTIVAL = "festival", "Festival / puja"
    WEDDING = "wedding", "Wedding / function"
    INTERVIEW = "interview", "Interview"
    OTHER = "other", "Other"


class Weather(models.TextChoices):
    HOT = "hot", "Hot"
    PLEASANT = "pleasant", "Pleasant"
    HUMID = "humid", "Humid"
    RAINY = "rainy", "Rainy"
    COLD = "cold", "Cold"


class OwnedQuerySet(models.QuerySet):
    def for_user(self, user):
        """The only way views should fetch rows: always scoped to one owner."""
        return self.filter(owner=user)


class Item(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="items"
    )
    name = models.CharField(max_length=80, help_text="e.g. Navy linen shirt")
    category = models.CharField(max_length=12, choices=Category.choices)
    colour = models.CharField(max_length=10, choices=Colour.choices)
    pattern = models.CharField(max_length=10, choices=Pattern.choices, default=Pattern.SOLID)
    photo = models.ImageField(upload_to="items/", blank=True)

    brand = models.CharField(max_length=60, blank=True)
    price = models.DecimalField(
        "price (₹)",
        max_digits=9,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    purchase_date = models.DateField(null=True, blank=True)

    fabric = models.CharField(max_length=10, choices=Fabric.choices, blank=True)
    suits_summer = models.BooleanField("summer", default=True)
    suits_monsoon = models.BooleanField("monsoon", default=True)
    suits_winter = models.BooleanField("winter", default=True)
    formality = models.CharField(max_length=8, choices=Formality.choices, default=Formality.CASUAL)

    size = models.CharField(max_length=20, blank=True, help_text="e.g. M, 40, 32x32, UK 9")
    fit_notes = models.TextField(
        max_length=500, blank=True, help_text="e.g. Slightly loose at shoulders"
    )

    retired = models.BooleanField(
        default=False, help_text="Donated or worn out. Kept so old outfit logs stay complete."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = OwnedQuerySet.as_manager()

    class Meta:
        ordering = ["category", "name"]
        indexes = [models.Index(fields=["owner", "category"])]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("wardrobe:item_detail", args=[self.pk])

    @property
    def swatch(self) -> str:
        return COLOUR_HEX.get(self.colour, "#999")

    @property
    def swatch_is_light(self) -> bool:
        return self.colour in LIGHT_COLOURS

    @property
    def initials(self) -> str:
        return "".join(word[0] for word in self.name.split()[:2]).upper()

    @property
    def seasons(self) -> list[str]:
        flags = [
            ("Summer", self.suits_summer),
            ("Monsoon", self.suits_monsoon),
            ("Winter", self.suits_winter),
        ]
        return [name for name, on in flags if on]


class OutfitLog(models.Model):
    """One outfit worn. Several per day are allowed (college, then gym)."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="outfit_logs"
    )
    date = models.DateField(default=timezone.localdate)
    items = models.ManyToManyField(Item, related_name="outfits")
    occasion = models.CharField(max_length=10, choices=Occasion.choices, default=Occasion.COLLEGE)
    weather = models.CharField(max_length=10, choices=Weather.choices, blank=True)
    temperature_c = models.FloatField(null=True, blank=True)
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    notes = models.TextField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OwnedQuerySet.as_manager()

    class Meta:
        ordering = ["-date", "-created_at"]
        indexes = [models.Index(fields=["owner", "date"])]

    def __str__(self):
        return f"{self.date:%d %b %Y} · {self.get_occasion_display()}"

    @property
    def stars(self) -> str:
        return "★" * (self.rating or 0)
