from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.kindergartens.models import Kindergarten, Group


class Menu(models.Model):
    """
    Model representing menu for a group in a kindergarten.
    """
    MENU_TYPE_CHOICES = [
        ('WEEKDAY', _('День недели')),
        ('DATE', _('Конкретная дата')),
    ]
    
    kindergarten = models.ForeignKey(
        Kindergarten,
        on_delete=models.CASCADE,
        related_name='menus',
        verbose_name=_("Детский сад")
    )
    
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name='menus',
        verbose_name=_("Группа")
    )
    
    menu_type = models.CharField(
        max_length=10,
        choices=MENU_TYPE_CHOICES,
        verbose_name=_("Тип меню")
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
        unique_together = ['kindergarten', 'group', 'menu_type', 'day_of_week', 'date']
        verbose_name = _("Меню")
        verbose_name_plural = _("Меню")
        ordering = ['kindergarten', 'group', 'date', 'day_of_week']
    
    def __str__(self):
        if self.menu_type == 'WEEKDAY':
            return f"{self.group.name} - {self.get_day_of_week_display()} - Меню"
        else:
            return f"{self.group.name} - {self.date} - Меню"
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate that either day_of_week or date is provided based on menu_type
        if self.menu_type == 'WEEKDAY':
            if self.date:
                raise models.ValidationError({
                    'date': _('Для типа "День недели" поле даты не должно быть заполнено')
                })
            if self.day_of_week is None:
                raise models.ValidationError({
                    'day_of_week': _('Для типа "День недели" необходимо указать день недели')
                })
        elif self.menu_type == 'DATE':
            if self.day_of_week:
                raise models.ValidationError({
                    'day_of_week': _('Для типа "Конкретная дата" поле дня недели не должно быть заполнено')
                })
            if self.date is None:
                raise models.ValidationError({
                    'date': _('Для типа "Конкретная дата" необходимо указать дату')
                })


class MenuDetail(models.Model):
    """
    Model representing detailed menu items for a menu.
    """
    MEAL_TYPE_CHOICES = [
        ('BREAKFAST', _('Завтрак')),
        ('SNACK', _('Перекус')),
        ('LUNCH', _('Обед')),
        ('AFTERNOON_SNACK', _('Полдник')),
        ('DINNER', _('Ужин')),
    ]
    
    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='details',
        verbose_name=_("Меню")
    )
    
    meal_type = models.CharField(
        max_length=20,
        choices=MEAL_TYPE_CHOICES,
        verbose_name=_("Тип приема пищи")
    )
    
    dish_names = models.CharField(
        max_length=500,
        verbose_name=_("Названия блюд")
    )
    
    def get_meal_order(self):
        """Returns the order of meal type"""
        order = {
            'BREAKFAST': 1,
            'SNACK': 2,
            'LUNCH': 3,
            'AFTERNOON_SNACK': 4,
            'DINNER': 5,
        }
        return order.get(self.meal_type, 99)
    
    class Meta:
        unique_together = ['menu', 'meal_type']
        verbose_name = _("Детали меню")
        verbose_name_plural = _("Детали меню")
        ordering = ['meal_type']
    
    def __str__(self):
        return f"{self.get_meal_type_display()} - {self.dish_names[:50]}..."
    
    def get_meal_order(self):
        """Returns the order of meal type"""
        order = {
            'BREAKFAST': 1,
            'SNACK': 2,
            'LUNCH': 3,
            'AFTERNOON_SNACK': 4,
            'DINNER': 5,
        }
        return order.get(self.meal_type, 999)
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate that dish_names is not empty
        if not self.dish_names.strip():
            raise models.ValidationError({
                'dish_names': _('Названия блюд не могут быть пустыми')
            })