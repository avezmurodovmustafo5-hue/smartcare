from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from apps.kindergartens.models import Kindergarten, Group


User = get_user_model()


@receiver(post_save, sender=Kindergarten)
def create_default_group(sender, instance, created, **kwargs):
    """
    Create a default group when a new kindergarten is created.
    """
    if created:
        # Create a default group if none exists
        if not instance.groups.exists():
            Group.objects.create(
                name="Группа 1",
                kindergarten=instance
            )