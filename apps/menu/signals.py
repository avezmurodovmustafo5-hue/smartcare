from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.menu.models import Menu


@receiver(post_save, sender=Menu)
def menu_updated_notification(sender, instance, created, **kwargs):
    """
    Send notification when menu is updated.
    """
    action = "создано" if created else "обновлено"
    print(f"Menu for {instance.group.name} in {instance.kindergarten.name} has been {action}")