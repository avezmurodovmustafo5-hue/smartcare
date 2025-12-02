from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.applications.models import OnlineApplication


@receiver(post_save, sender=OnlineApplication)
def send_application_notification(sender, instance, created, **kwargs):
    """
    Send notification when a new application is created.
    """
    if created:
        # In a real application, you would send an email or SMS notification
        # to the kindergarten director about the new application
        print(f"New application received for {instance.kindergarten.name}")
        print(f"Applicant: {instance.applicant_fio}, Child: {instance.child_fio}")