from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.schedule.models import DailySchedule


@receiver(post_save, sender=DailySchedule)
def schedule_updated_notification(sender, instance, created, **kwargs):
    """
    Send notification when schedule is updated.
    """
    action = "создано" if created else "обновлено"
    print(f"Schedule for {instance.group.name} in {instance.kindergarten.name} has been {action}")