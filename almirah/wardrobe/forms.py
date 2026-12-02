from django import forms
from django.db.models import Q
from django.utils import timezone
from PIL import UnidentifiedImageError

from .images import MAX_UPLOAD_BYTES, compress_photo
from .models import Item, OutfitLog, Weather


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            "photo",
            "name",
            "garment_type",
            "colour",
            "secondary_colour",
            "pattern",
            "formality",
            "fabric",
            "suits_summer",
            "suits_monsoon",
            "suits_winter",
            "fit_status",
            "condition",
            "care",
            "size",
            "fit_notes",
            "brand",
            "price",
            "purchase_date",
        ]
        widgets = {
            "photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "purchase_date": forms.DateInput(attrs={"type": "date"}),
            "fit_notes": forms.Textarea(attrs={"rows": 3}),
            "price": forms.NumberInput(attrs={"inputmode": "decimal", "step": "1"}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        # Only a brand-new upload needs processing; an unchanged photo is already stored.
        if photo and "photo" in self.changed_data:
            if photo.size > MAX_UPLOAD_BYTES:
                raise forms.ValidationError("Photo is too large (max 10 MB).")
            try:
                return compress_photo(photo)
            except (UnidentifiedImageError, OSError) as exc:
                raise forms.ValidationError("That file isn't a photo we can read.") from exc
        return photo

    def save(self, commit=True):
        old_photo = None
        if self.instance.pk and "photo" in self.changed_data:
            old_photo = Item.objects.get(pk=self.instance.pk).photo
        item = super().save(commit=commit)
        # Delete the replaced (or cleared) file so storage doesn't fill with orphans.
        if commit and old_photo and old_photo.name != item.photo.name:
            old_photo.delete(save=False)
        return item


RATING_CHOICES = [("", "Skip")] + [(n, "★" * n) for n in range(1, 6)]


class OutfitLogForm(forms.ModelForm):
    items = forms.ModelMultipleChoiceField(
        queryset=Item.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Tap at least one item you wore."},
    )
    rating = forms.TypedChoiceField(
        choices=RATING_CHOICES,
        coerce=int,
        empty_value=None,
        required=False,
        widget=forms.RadioSelect,
        label="How did it feel?",
    )

    class Meta:
        model = OutfitLog
        fields = ["date", "items", "occasion", "weather", "rating", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "occasion": forms.RadioSelect,
            "weather": forms.RadioSelect,
            "notes": forms.Textarea(attrs={"rows": 2, "placeholder": "Compliments, too tight, …"}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        # Security: only the logging user's own items are valid choices. A forged POST
        # with someone else's item id fails validation as "not one of the choices".
        items = Item.objects.for_user(user)
        if self.instance.pk:
            # Keep retired items that are already part of this outfit selectable.
            items = items.filter(Q(retired=False) | Q(outfits=self.instance)).distinct()
        else:
            items = items.filter(retired=False)
        self.fields["items"].queryset = items
        self.fields["weather"].choices = [("", "Skip")] + list(Weather.choices)

    def clean_date(self):
        day = self.cleaned_data["date"]
        if day > timezone.localdate():
            raise forms.ValidationError("You can't log an outfit for a future date.")
        return day
