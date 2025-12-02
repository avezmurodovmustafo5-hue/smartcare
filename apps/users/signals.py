from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from apps.kindergartens.models import ParentProfile


User = get_user_model()


@receiver(post_save, sender=User)
def create_parent_profile(sender, instance, created, **kwargs):
    """
    Create a ParentProfile when a new user with role 'PARENT' is created.
    """
    if created and instance.role == 'PARENT':
        ParentProfile.objects.create(user=instance)