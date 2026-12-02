from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Item


@receiver(post_delete, sender=Item)
def delete_photo_file(sender, instance, **kwargs):
    """Remove the stored photo when an item (or its owner's account) is deleted."""
    if instance.photo:
        instance.photo.delete(save=False)
