from django.contrib import admin

from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "category", "colour", "formality", "retired")
    list_filter = ("category", "formality", "retired")
    search_fields = ("name", "brand", "owner__username")
