from django import forms
from PIL import UnidentifiedImageError

from .images import MAX_UPLOAD_BYTES, compress_photo
from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = [
            "photo",
            "name",
            "category",
            "colour",
            "pattern",
            "formality",
            "fabric",
            "suits_summer",
            "suits_monsoon",
            "suits_winter",
            "brand",
            "price",
            "purchase_date",
            "size",
            "fit_notes",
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
