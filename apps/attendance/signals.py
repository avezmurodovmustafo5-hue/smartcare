from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.attendance.models import Attendance


@receiver(post_save, sender=Attendance)
def send_attendance_notification(sender, instance, created, **kwargs):
    """
    Send notification when attendance is marked.
    """
    if created or kwargs.get('updated'):
        # In a real application, you would send a notification to parents
        # about their child's attendance status
        status_messages = {
            'PRESENT': 'присутствовал(а)',
            'ABSENT': 'отсутствовал(а)',
            'CAME_BEFORE_LUNCH': 'прибыл(а) до обеда',
            'LEFT_AFTER_LUNCH': 'убыл(а) после обеда'
        }
        
        status_text = status_messages.get(instance.status, 'неизвестный статус')
        print(f"Attendance marked for {instance.child.fio}: {status_text}")