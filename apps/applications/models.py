from django.db import models
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from apps.kindergartens.models import Kindergarten


class OnlineApplication(models.Model):
    """
    Model representing an online application to a kindergarten.
    """
    RELATION_TYPE_CHOICES = [
        ('FATHER', _('Отец')),
        ('MOTHER', _('Мать')),
    ]
    
    GENDER_CHOICES = [
        ('M', _('Мальчик')),
        ('F', _('Девочка')),
    ]
    
    kindergarten = models.ForeignKey(
        Kindergarten,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name=_("Детский сад")
    )
    
    applicant_fio = models.CharField(
        max_length=200,
        verbose_name=_("ФИО заявителя")
    )
    
    applicant_relation_type = models.CharField(
        max_length=10,
        choices=RELATION_TYPE_CHOICES,
        verbose_name=_("Родство заявителя")
    )
    
    child_fio = models.CharField(
        max_length=200,
        verbose_name=_("ФИО ребенка")
    )
    
    child_gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        verbose_name=_("Пол ребенка")
    )
    
    child_dob = models.DateField(
        verbose_name=_("Дата рождения ребенка")
    )
    
    contact_phone = models.CharField(
        max_length=15,
        verbose_name=_("Контактный телефон"),
        validators=[
            RegexValidator(
                regex=r'^\+998\d{9}$',
                message=_("Неверный формат номера телефона"),
            )
        ]
    )
    
    application_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата подачи заявки")
    )
    
    is_read = models.BooleanField(
        default=False,
        verbose_name=_("Прочитано")
    )
    
    class Meta:
        verbose_name = _("Онлайн-заявка")
        verbose_name_plural = _("Онлайн-заявки")
        ordering = ['-application_date']
    
    def __str__(self):
        return f"{self.applicant_fio} - {self.child_fio}"
    
    def get_child_age(self):
        """Calculate child's age at the time of application"""
        from datetime import date
        today = date.today()
        age = today.year - self.child_dob.year - (
            (today.month, today.day) < (self.child_dob.month, self.child_dob.day)
        )
        return age
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate child age (should be between 1 and 8 years for application)
        age = self.get_child_age()
        if age < 1 or age > 8:
            raise models.ValidationError({
                'child_dob': _('Возраст ребенка для заявки должен быть от 1 до 8 лет')
            })