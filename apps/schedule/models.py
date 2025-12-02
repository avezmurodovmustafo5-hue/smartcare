from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.kindergartens.models import Kindergarten, Group


class DailySchedule(models.Model):
    """
    Model representing daily schedule for a group in a kindergarten.
    """
    SCHEDULE_TYPE_CHOICES = [
        ('WEEKDAY', _('День недели')),
        ('DATE', _('Конкретная дата')),
    ]
    
    kindergarten = models.ForeignKey(
        Kindergarten,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name=_("Детский сад")
    )
    
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name=_("Группа")
    )
    
    schedule_type = models.CharField(
        max_length=10,
        choices=SCHEDULE_TYPE_CHOICES,
        verbose_name=_("Тип расписания")
    )
    
    day_of_week = models.IntegerField(
        choices=[(i, i) for i in range(1, 8)],  # 1-7 for Monday-Sunday
        null=True,
        blank=True,
        verbose_name=_("День недели")
    )
    
    date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Дата")
    )
    
    is_template = models.BooleanField(
        default=False,
        verbose_name=_("Шаблон")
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
        unique_together = ['kindergarten', 'group', 'schedule_type', 'day_of_week', 'date']
        verbose_name = _("Расписание дня")
        verbose_name_plural = _("Расписания дня")
        ordering = ['kindergarten', 'group', 'date', 'day_of_week']
    
    def __str__(self):
        if self.schedule_type == 'WEEKDAY':
            return f"{self.group.name} - {self.get_day_of_week_display()}"
        else:
            return f"{self.group.name} - {self.date}"
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate that either day_of_week or date is provided based on schedule_type
        if self.schedule_type == 'WEEKDAY':
            if self.date:
                raise models.ValidationError({
                    'date': _('Для типа "День недели" поле даты не должно быть заполнено')
                })
            if self.day_of_week is None:
                raise models.ValidationError({
                    'day_of_week': _('Для типа "День недели" необходимо указать день недели')
                })
        elif self.schedule_type == 'DATE':
            if self.day_of_week:
                raise models.ValidationError({
                    'day_of_week': _('Для типа "Конкретная дата" поле дня недели не должно быть заполнено')
                })
            if self.date is None:
                raise models.ValidationError({
                    'date': _('Для типа "Конкретная дата" необходимо указать дату')
                })


class ScheduleDetail(models.Model):
    """
    Model representing detailed schedule items for a daily schedule.
    """
    schedule = models.ForeignKey(
        DailySchedule,
        on_delete=models.CASCADE,
        related_name='details',
        verbose_name=_("Расписание")
    )
    
    start_time = models.TimeField(
        verbose_name=_("Начало")
    )
    
    end_time = models.TimeField(
        verbose_name=_("Окончание")
    )
    
    activity_name = models.CharField(
        max_length=200,
        verbose_name=_("Вид деятельности")
    )
    
    class Meta:
        verbose_name = _("Детали расписания")
        verbose_name_plural = _("Детали расписаний")
        ordering = ['start_time']
    
    def __str__(self):
        return f"{self.activity_name} ({self.start_time}-{self.end_time})"
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate that end_time is after start_time
        if self.end_time and self.start_time and self.end_time <= self.start_time:
            raise models.ValidationError({
                'end_time': _('Время окончания должно быть позже времени начала')
            })