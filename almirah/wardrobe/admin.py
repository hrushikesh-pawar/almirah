from django.contrib import admin

from .models import Item, OutfitLog


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "garment_type", "colour", "formality", "fit_status", "retired")
    list_filter = ("category", "formality", "fit_status", "condition", "care", "retired")
    search_fields = ("name", "brand", "owner__username")


@admin.register(OutfitLog)
class OutfitLogAdmin(admin.ModelAdmin):
    list_display = ("date", "owner", "occasion", "weather", "rating")
    list_filter = ("occasion", "weather")
    date_hierarchy = "date"
