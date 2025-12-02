from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.kindergartens.models import Child


class Attendance(models.Model):
    """
    Model representing attendance records for children.
    """
    STATUS_CHOICES = [
        ('PRESENT', _('Присутствовал')),
        ('ABSENT', _('Отсутствовал')),
        ('CAME_BEFORE_LUNCH', _('Прибыл до обеда')),
        ('LEFT_AFTER_LUNCH', _('Убыл после обеда')),
    ]
    
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        verbose_name=_("Ребенок")
    )
    
    date = models.DateField(
        verbose_name=_("Дата")
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name=_("Статус")
    )
    
    reason = models.TextField(
        blank=True,
        verbose_name=_("Причина отсутствия")
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата создания")
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Дата обновления")
    )
    
    class Meta:
        unique_together = ['child', 'date']
        verbose_name = _("Посещаемость")
        verbose_name_plural = _("Посещаемость")
        ordering = ['-date', 'child__fio']
    
    def __str__(self):
        return f"{self.child.fio} - {self.date} - {self.get_status_display()}"
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate date is not in the future
        from datetime import date
        if self.date > date.today():
            raise models.ValidationError({
                'date': _('Дата посещаемости не может быть в будущем')
            })
        
        # Validate that reason is provided for absent status
        if self.status == 'ABSENT' and not self.reason:
            raise models.ValidationError({
                'reason': _('Причина обязательна при отсутствии')
            })