from django.apps import AppConfig


class WardrobeConfig(AppConfig):
    name = "almirah.wardrobe"
    label = "wardrobe"

    def ready(self):
        from . import signals  # noqa: F401  (registers signal handlers)
