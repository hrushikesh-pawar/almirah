"""Stylist review: garment type, fit status, condition, care, secondary colour.

Existing rows are converted, not dropped: each old category gets a sensible garment type,
"Ethnic / festive" formality becomes "Occasion / festive", and a blank fabric becomes
"Unknown". The maps are copied here (not imported) so this migration never changes
when the models do.
"""

from django.db import migrations, models

OLD_CATEGORY_TO_GARMENT = {
    "top": "shirt",
    "bottom": "trousers",
    "set": "kurta",
    "layer": "jacket",
    "footwear": "sneakers",
    "accessory": "other",
    "active": "tshirt",
}
GARMENT_ROLE = {
    "shirt": "top",
    "trousers": "bottom",
    "kurta": "top",
    "jacket": "layer",
    "sneakers": "footwear",
    "other": "accessory",
    "tshirt": "top",
}


def convert_items(apps, schema_editor):
    Item = apps.get_model("wardrobe", "Item")
    for item in Item.objects.all():
        item.garment_type = OLD_CATEGORY_TO_GARMENT.get(item.category, "other")
        item.category = GARMENT_ROLE[item.garment_type]
        if item.formality == "ethnic":
            item.formality = "occasion"
        if not item.fabric:
            item.fabric = "unknown"
        item.save(update_fields=["garment_type", "category", "formality", "fabric"])


class Migration(migrations.Migration):
    dependencies = [
        ("wardrobe", "0002_outfitlog"),
    ]

    operations = [
        migrations.AddField(
            model_name="item",
            name="garment_type",
            field=models.CharField(default="other", max_length=14),
            preserve_default=False,
        ),
        migrations.RunPython(convert_items, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="item",
            name="garment_type",
            field=models.CharField(
                choices=[
                    (
                        "Top",
                        [
                            ("shirt", "Shirt"),
                            ("tshirt", "T-shirt"),
                            ("polo", "Polo"),
                            ("kurta", "Kurta"),
                            ("short_kurta", "Short kurta"),
                            ("pathani", "Pathani kurta"),
                        ],
                    ),
                    (
                        "Bottom",
                        [
                            ("jeans", "Jeans"),
                            ("chinos", "Chinos"),
                            ("trousers", "Formal trousers"),
                            ("shorts", "Shorts"),
                            ("trackpants", "Track pants / joggers"),
                            ("pyjama", "Kurta pyjama / straight pants"),
                            ("churidar", "Churidar"),
                            ("dhoti", "Dhoti / veshti / mundu"),
                            ("lungi", "Lungi"),
                        ],
                    ),
                    (
                        "Layer / outerwear",
                        [
                            ("blazer", "Blazer / suit jacket"),
                            ("jacket", "Jacket"),
                            ("overshirt", "Overshirt"),
                            ("hoodie", "Hoodie / sweatshirt"),
                            ("sweater", "Sweater / cardigan"),
                            ("nehru", "Nehru / modi jacket"),
                            ("bandhgala", "Bandhgala / Jodhpuri jacket"),
                            ("sherwani", "Sherwani / achkan"),
                        ],
                    ),
                    (
                        "Footwear",
                        [
                            ("sneakers", "Sneakers"),
                            ("sports_shoes", "Sports shoes"),
                            ("formal_shoes", "Formal shoes"),
                            ("loafers", "Loafers"),
                            ("sandals", "Sandals / floaters"),
                            ("chappals", "Chappals / slippers"),
                            ("kolhapuri", "Kolhapuri"),
                            ("mojari", "Mojari / jutti"),
                        ],
                    ),
                    (
                        "Accessory",
                        [
                            ("watch", "Watch"),
                            ("belt", "Belt"),
                            ("cap", "Cap / hat"),
                            ("bag", "Bag"),
                            ("sunglasses", "Sunglasses"),
                            ("stole", "Stole / shawl / dupatta"),
                            ("headwear", "Safa / pagdi / topi"),
                            ("other", "Other"),
                        ],
                    ),
                ],
                max_length=14,
            ),
        ),
        migrations.AlterField(
            model_name="item",
            name="category",
            field=models.CharField(
                choices=[
                    ("top", "Top"),
                    ("bottom", "Bottom"),
                    ("layer", "Layer / outerwear"),
                    ("footwear", "Footwear"),
                    ("accessory", "Accessory"),
                ],
                editable=False,
                max_length=12,
                verbose_name="role",
            ),
        ),
        migrations.AlterField(
            model_name="item",
            name="colour",
            field=models.CharField(
                choices=[
                    ("black", "Black"),
                    ("white", "White"),
                    ("cream", "Cream / off-white"),
                    ("grey", "Grey"),
                    ("navy", "Navy"),
                    ("blue", "Blue"),
                    ("sky", "Light blue"),
                    ("teal", "Teal / bottle green"),
                    ("green", "Green"),
                    ("olive", "Olive"),
                    ("beige", "Beige / khaki"),
                    ("brown", "Brown"),
                    ("maroon", "Maroon"),
                    ("red", "Red"),
                    ("pink", "Pink"),
                    ("lavender", "Lavender / pastel"),
                    ("yellow", "Yellow / mustard"),
                    ("orange", "Orange / rust"),
                    ("purple", "Purple"),
                    ("multi", "Multicolour"),
                ],
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name="item",
            name="secondary_colour",
            field=models.CharField(
                blank=True,
                choices=[
                    ("black", "Black"),
                    ("white", "White"),
                    ("cream", "Cream / off-white"),
                    ("grey", "Grey"),
                    ("navy", "Navy"),
                    ("blue", "Blue"),
                    ("sky", "Light blue"),
                    ("teal", "Teal / bottle green"),
                    ("green", "Green"),
                    ("olive", "Olive"),
                    ("beige", "Beige / khaki"),
                    ("brown", "Brown"),
                    ("maroon", "Maroon"),
                    ("red", "Red"),
                    ("pink", "Pink"),
                    ("lavender", "Lavender / pastel"),
                    ("yellow", "Yellow / mustard"),
                    ("orange", "Orange / rust"),
                    ("purple", "Purple"),
                    ("multi", "Multicolour"),
                ],
                help_text="For checks, stripes or contrast trim.",
                max_length=10,
            ),
        ),
        migrations.AlterField(
            model_name="item",
            name="fabric",
            field=models.CharField(
                choices=[
                    ("unknown", "Unknown"),
                    ("cotton", "Cotton"),
                    ("linen", "Linen"),
                    ("denim", "Denim"),
                    ("khadi", "Khadi"),
                    ("viscose", "Viscose / rayon"),
                    ("modal", "Modal / lyocell (Tencel)"),
                    ("silk", "Silk"),
                    ("wool", "Wool"),
                    ("polyester", "Polyester"),
                    ("blend", "Blend"),
                    ("leather", "Leather"),
                    ("other", "Other"),
                ],
                default="unknown",
                max_length=10,
            ),
        ),
        migrations.AlterField(
            model_name="item",
            name="formality",
            field=models.CharField(
                choices=[
                    ("sports", "Sports / gym"),
                    ("casual", "Casual"),
                    ("smart", "Smart casual"),
                    ("formal", "Formal"),
                    ("occasion", "Occasion / festive"),
                ],
                default="casual",
                max_length=8,
            ),
        ),
        migrations.AddField(
            model_name="item",
            name="fit_status",
            field=models.CharField(
                choices=[
                    ("good", "Fits well"),
                    ("alterable", "Needs alteration"),
                    ("poor", "Poor fit"),
                ],
                default="good",
                max_length=10,
                verbose_name="fit",
            ),
        ),
        migrations.AddField(
            model_name="item",
            name="condition",
            field=models.CharField(
                choices=[
                    ("new", "New"),
                    ("good", "Good"),
                    ("worn", "Worn"),
                    ("repair", "Needs repair"),
                ],
                default="good",
                max_length=8,
            ),
        ),
        migrations.AddField(
            model_name="item",
            name="care",
            field=models.CharField(
                choices=[
                    ("machine", "Machine wash"),
                    ("hand", "Hand wash"),
                    ("dry_clean", "Dry clean only"),
                ],
                default="machine",
                max_length=10,
            ),
        ),
    ]
