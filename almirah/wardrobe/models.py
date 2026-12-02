from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Category(models.TextChoices):
    """The garment's role in an outfit. Derived from its garment type, never entered."""

    TOP = "top", "Top"
    BOTTOM = "bottom", "Bottom"
    LAYER = "layer", "Layer / outerwear"
    FOOTWEAR = "footwear", "Footwear"
    ACCESSORY = "accessory", "Accessory"


class Tradition(models.TextChoices):
    WESTERN = "western", "Western"
    INDIAN = "indian", "Indian"


W, IN = Tradition.WESTERN, Tradition.INDIAN

# (value, label, role, tradition). One list drives the form's grouped dropdown and the
# derived role and tradition, so adding a garment is a one-line change.
GARMENT_TYPES = [
    ("shirt", "Shirt", Category.TOP, W),
    ("tshirt", "T-shirt", Category.TOP, W),
    ("polo", "Polo", Category.TOP, W),
    ("kurta", "Kurta", Category.TOP, IN),
    ("short_kurta", "Short kurta", Category.TOP, IN),
    ("pathani", "Pathani kurta", Category.TOP, IN),
    ("jeans", "Jeans", Category.BOTTOM, W),
    ("chinos", "Chinos", Category.BOTTOM, W),
    ("trousers", "Formal trousers", Category.BOTTOM, W),
    ("shorts", "Shorts", Category.BOTTOM, W),
    ("trackpants", "Track pants / joggers", Category.BOTTOM, W),
    ("pyjama", "Kurta pyjama / straight pants", Category.BOTTOM, IN),
    ("churidar", "Churidar", Category.BOTTOM, IN),
    ("dhoti", "Dhoti / veshti / mundu", Category.BOTTOM, IN),
    ("lungi", "Lungi", Category.BOTTOM, IN),
    ("blazer", "Blazer / suit jacket", Category.LAYER, W),
    ("jacket", "Jacket", Category.LAYER, W),
    ("overshirt", "Overshirt", Category.LAYER, W),
    ("hoodie", "Hoodie / sweatshirt", Category.LAYER, W),
    ("sweater", "Sweater / cardigan", Category.LAYER, W),
    ("nehru", "Nehru / modi jacket", Category.LAYER, IN),
    ("bandhgala", "Bandhgala / Jodhpuri jacket", Category.LAYER, IN),
    ("sherwani", "Sherwani / achkan", Category.LAYER, IN),
    ("sneakers", "Sneakers", Category.FOOTWEAR, W),
    ("sports_shoes", "Sports shoes", Category.FOOTWEAR, W),
    ("formal_shoes", "Formal shoes", Category.FOOTWEAR, W),
    ("loafers", "Loafers", Category.FOOTWEAR, W),
    ("sandals", "Sandals / floaters", Category.FOOTWEAR, W),
    ("chappals", "Chappals / slippers", Category.FOOTWEAR, W),
    ("kolhapuri", "Kolhapuri", Category.FOOTWEAR, IN),
    ("mojari", "Mojari / jutti", Category.FOOTWEAR, IN),
    ("watch", "Watch", Category.ACCESSORY, W),
    ("belt", "Belt", Category.ACCESSORY, W),
    ("cap", "Cap / hat", Category.ACCESSORY, W),
    ("bag", "Bag", Category.ACCESSORY, W),
    ("sunglasses", "Sunglasses", Category.ACCESSORY, W),
    ("stole", "Stole / shawl / dupatta", Category.ACCESSORY, IN),
    ("headwear", "Safa / pagdi / topi", Category.ACCESSORY, IN),
    ("other", "Other", Category.ACCESSORY, W),
]
GARMENT_ROLE = {value: role for value, _, role, _ in GARMENT_TYPES}
GARMENT_TRADITION = {value: tradition for value, _, _, tradition in GARMENT_TYPES}
GARMENT_TYPE_CHOICES = [
    (role.label, [(v, label) for v, label, r, _ in GARMENT_TYPES if r == role]) for role in Category
]


class Colour(models.TextChoices):
    BLACK = "black", "Black"
    WHITE = "white", "White"
    CREAM = "cream", "Cream / off-white"
    GREY = "grey", "Grey"
    NAVY = "navy", "Navy"
    BLUE = "blue", "Blue"
    SKY = "sky", "Light blue"
    TEAL = "teal", "Teal / bottle green"
    GREEN = "green", "Green"
    OLIVE = "olive", "Olive"
    BEIGE = "beige", "Beige / khaki"
    BROWN = "brown", "Brown"
    MAROON = "maroon", "Maroon"
    RED = "red", "Red"
    PINK = "pink", "Pink"
    LAVENDER = "lavender", "Lavender / pastel"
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
    Colour.TEAL: "#1f6b66",
    Colour.GREEN: "#2f7a4c",
    Colour.OLIVE: "#6b6b2e",
    Colour.BEIGE: "#bba57f",
    Colour.BROWN: "#6e4528",
    Colour.MAROON: "#6d1f2c",
    Colour.RED: "#c0392b",
    Colour.PINK: "#d98aa6",
    Colour.LAVENDER: "#b9a7d6",
    Colour.YELLOW: "#d4a72c",
    Colour.ORANGE: "#c8642e",
    Colour.PURPLE: "#6c4a9c",
    Colour.MULTI: "#7a5c8a",
}

# Light swatches need dark initials to stay readable.
LIGHT_COLOURS = {
    Colour.WHITE,
    Colour.CREAM,
    Colour.BEIGE,
    Colour.SKY,
    Colour.YELLOW,
    Colour.PINK,
    Colour.LAVENDER,
}


class Pattern(models.TextChoices):
    SOLID = "solid", "Solid"
    STRIPED = "striped", "Striped"
    CHECKED = "checked", "Checked"
    PRINTED = "printed", "Printed"
    TEXTURED = "textured", "Textured / embroidered"


class Fabric(models.TextChoices):
    UNKNOWN = "unknown", "Unknown"
    COTTON = "cotton", "Cotton"
    LINEN = "linen", "Linen"
    DENIM = "denim", "Denim"
    KHADI = "khadi", "Khadi"
    VISCOSE = "viscose", "Viscose / rayon"
    MODAL = "modal", "Modal / lyocell (Tencel)"
    SILK = "silk", "Silk"
    WOOL = "wool", "Wool"
    POLYESTER = "polyester", "Polyester"
    BLEND = "blend", "Blend"
    LEATHER = "leather", "Leather"
    OTHER = "other", "Other"


class Formality(models.TextChoices):
    """One scale from least to most dressed-up. Indian vs Western is a separate axis."""

    SPORTS = "sports", "Sports / gym"
    CASUAL = "casual", "Casual"
    SMART = "smart", "Smart casual"
    FORMAL = "formal", "Formal"
    OCCASION = "occasion", "Occasion / festive"


class FitStatus(models.TextChoices):
    GOOD = "good", "Fits well"
    ALTERABLE = "alterable", "Needs alteration"
    POOR = "poor", "Poor fit"


class Condition(models.TextChoices):
    NEW = "new", "New"
    GOOD = "good", "Good"
    WORN = "worn", "Worn"
    REPAIR = "repair", "Needs repair"


class Care(models.TextChoices):
    MACHINE = "machine", "Machine wash"
    HAND = "hand", "Hand wash"
    DRY_CLEAN = "dry_clean", "Dry clean only"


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

    def in_outfit_order(self):
        """Tops, bottoms, layers, footwear, accessories — head to toe, not alphabetical."""
        order = models.Case(
            *[models.When(category=role, then=i) for i, role in enumerate(Category.values)],
            output_field=models.IntegerField(),
        )
        return self.order_by(order, "name")


class Item(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="items"
    )
    name = models.CharField(max_length=80, help_text="e.g. Navy linen shirt")
    garment_type = models.CharField(max_length=14, choices=GARMENT_TYPE_CHOICES)
    # Set from garment_type in save(); stored so the closet can filter by it.
    category = models.CharField("role", max_length=12, choices=Category.choices, editable=False)
    colour = models.CharField(max_length=10, choices=Colour.choices)
    secondary_colour = models.CharField(
        max_length=10,
        choices=Colour.choices,
        blank=True,
        help_text="For checks, stripes or contrast trim.",
    )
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

    fabric = models.CharField(max_length=10, choices=Fabric.choices, default=Fabric.UNKNOWN)
    suits_summer = models.BooleanField("summer", default=True)
    suits_monsoon = models.BooleanField("monsoon", default=True)
    suits_winter = models.BooleanField("winter", default=True)
    formality = models.CharField(max_length=8, choices=Formality.choices, default=Formality.CASUAL)

    fit_status = models.CharField(
        "fit", max_length=10, choices=FitStatus.choices, default=FitStatus.GOOD
    )
    condition = models.CharField(max_length=8, choices=Condition.choices, default=Condition.GOOD)
    care = models.CharField(max_length=10, choices=Care.choices, default=Care.MACHINE)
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

    def save(self, *args, **kwargs):
        self.category = GARMENT_ROLE[self.garment_type]
        update_fields = kwargs.get("update_fields")
        if update_fields is not None and "garment_type" in update_fields:
            kwargs["update_fields"] = {*update_fields, "category"}
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("wardrobe:item_detail", args=[self.pk])

    @property
    def tradition(self) -> str:
        return GARMENT_TRADITION[self.garment_type]

    def get_tradition_display(self) -> str:
        return Tradition(self.tradition).label

    @property
    def swatch(self) -> str:
        """CSS background: one colour, or a diagonal split when there's a second colour."""
        main = COLOUR_HEX.get(self.colour, "#999")
        if not self.secondary_colour or self.secondary_colour == self.colour:
            return main
        second = COLOUR_HEX.get(self.secondary_colour, "#999")
        return f"linear-gradient(135deg, {main} 50%, {second} 50%)"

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
