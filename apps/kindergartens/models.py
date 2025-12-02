from django.db import models
from django.core.validators import RegexValidator, MinLengthValidator
from django.utils.translation import gettext_lazy as _
from apps.users.models import CustomUser


class Kindergarten(models.Model):
    """
    Model representing a kindergarten in the system.
    Contains information about the kindergarten, its license, address,
    schedule and other characteristics.
    """
    
    # Constants for choices
    KINDERGARTEN_TYPE_CHOICES = [
        ('PRIVATE', _('Частный')),
        ('PPP', _('ГЧП')),
        ('FAMILY', _('Семейный')),
    ]
    
    MEALS_COUNT_CHOICES = [
        (1, _('1 прием пищи')),
        (2, _('2 приема пищи')),
        (3, _('3 приема пищи')),
        (4, _('4 приема пищи')),
        (5, _('5 приемов пищи')),
    ]
    
    # Core fields
    name = models.CharField(
        max_length=200,
        verbose_name=_("Название"),
        help_text=_("Полное название детского сада")
    )
    
    type = models.CharField(
        max_length=20,
        choices=KINDERGARTEN_TYPE_CHOICES,
        verbose_name=_("Тип детского сада"),
        default='PRIVATE'
    )
    
    # License information
    license_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("Номер лицензии"),
        validators=[
            RegexValidator(
                regex=r'^LIC-\d{4}-\d{3}$',
                message=_("Номер лицензии должен быть в формате LIC-YYYY-NNN")
            )
        ]
    )
    
    license_expiry_date = models.DateField(
        verbose_name=_("Срок действия лицензии")
    )
    
    # Address fields with proper indexing
    region = models.CharField(
        max_length=100,
        verbose_name=_("Регион"),
        db_index=True
    )
    
    city = models.CharField(
        max_length=100,
        verbose_name=_("Город"),
        db_index=True
    )
    
    district = models.CharField(
        max_length=100,
        verbose_name=_("Район"),
        db_index=True
    )
    
    street = models.CharField(
        max_length=200,
        verbose_name=_("Улица")
    )
    
    house = models.CharField(
        max_length=20,
        verbose_name=_("Дом")
    )
    
    landmark = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Ориентир")
    )
    
    # Location and operational info
    location = models.URLField(
        blank=True,
        verbose_name=_("Координаты/URL"),
        help_text=_("Ссылка на карту или координаты")
    )
    
    working_hours = models.CharField(
        max_length=50,
        default="8:00-18:00",
        verbose_name=_("Часы работы"),
        help_text=_("Формат: ЧЧ:ММ-ЧЧ:ММ")
    )
    
    meals_count = models.IntegerField(
        choices=MEALS_COUNT_CHOICES,
        default=3,
        verbose_name=_("Количество приемов пищи")
    )
    
    teaching_languages = models.CharField(
        max_length=200,
        verbose_name=_("Языки обучения"),
        help_text=_("Перечислите через запятую")
    )
    
    extra_circles = models.TextField(
        blank=True,
        verbose_name=_("Дополнительные кружки"),
        help_text=_("Описание доступных кружков и секций")
    )
    
    comment = models.TextField(
        blank=True,
        verbose_name=_("Комментарий"),
        help_text=_("Дополнительная информация о детском саде")
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Активен"),
        help_text=_("Неактивные детские сады скрываются из публичного доступа")
    )
    
    # Relationships
    director = models.OneToOneField(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='kindergarten_director',
        verbose_name=_("Директор")
    )
    
    # Metadata
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата создания")
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Дата обновления")
    )
    
    class Meta:
        verbose_name = _("Детский сад")
        verbose_name_plural = _("Детские сады")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['type', 'region', 'city']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        """Get URL for kindergarten detail page"""
        from django.urls import reverse
        return reverse('kindergartens:detail', kwargs={'pk': self.pk})
    
    def is_license_valid(self):
        """Check if license is still valid"""
        from datetime import date
        return self.license_expiry_date >= date.today()
    is_license_valid.boolean = True
    is_license_valid.short_description = _("Лицензия действительна")
    
    def get_children_count(self):
        """Get total number of children in all groups"""
        return self.groups.aggregate(
            total=models.Count('children')
        )['total'] or 0
    get_children_count.short_description = _("Количество детей")
    
    def get_educators_count(self):
        """Get number of unique educators"""
        return self.groups.values('educator').exclude(educator=None).count()
    get_educators_count.short_description = _("Количество воспитателей")
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate license expiry date
        from datetime import date
        if self.license_expiry_date and self.license_expiry_date < date.today():
            raise models.ValidationError({
                'license_expiry_date': _(
                    'Срок действия лицензии не может быть в прошлом'
                )
            })
        
        # Validate teaching languages
        valid_languages = ['Uzbek', 'Russian', 'English', 'Karakalpak']
        languages = [lang.strip() for lang in self.teaching_languages.split(',')]
        
        for language in languages:
            if language and language not in valid_languages:
                raise models.ValidationError({
                    'teaching_languages': _(
                        f'Недопустимый язык: {language}. '
                        f'Допустимые языки: {", ".join(valid_languages)}'
                    )
                })


class Group(models.Model):
    """
    Model representing a group in a kindergarten.
    """
    name = models.CharField(
        max_length=100,
        verbose_name=_("Название группы")
    )
    
    kindergarten = models.ForeignKey(
        Kindergarten,
        on_delete=models.CASCADE,
        related_name='groups',
        verbose_name=_("Детский сад")
    )
    
    educator = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='educator_groups',
        verbose_name=_("Воспитатель")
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
        unique_together = ['name', 'kindergarten']
        verbose_name = _("Группа")
        verbose_name_plural = _("Группы")
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.kindergarten.name}"
    
    def get_children_count(self):
        """Get number of children in the group"""
        return self.children.count()
    get_children_count.short_description = _("Количество детей")


class ParentProfile(models.Model):
    """
    Model representing parent profile information.
    """
    RELATION_TYPE_CHOICES = [
        ('FATHER', _('Отец')),
        ('MOTHER', _('Мать')),
    ]
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='parent_profile',
        verbose_name=_("Пользователь")
    )
    
    relation_type = models.CharField(
        max_length=10,
        choices=RELATION_TYPE_CHOICES,
        verbose_name=_("Родство")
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
        verbose_name = _("Профиль родителя")
        verbose_name_plural = _("Профили родителей")
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_relation_display()}"


class Child(models.Model):
    """
    Model representing a child in the system.
    """
    GENDER_CHOICES = [
        ('M', _('Мальчик')),
        ('F', _('Девочка')),
    ]
    
    fio = models.CharField(
        max_length=200,
        verbose_name=_("ФИО")
    )
    
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        verbose_name=_("Пол")
    )
    
    dob = models.DateField(
        verbose_name=_("Дата рождения")
    )
    
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_("Группа")
    )
    
    parents = models.ManyToManyField(
        CustomUser,
        through='ChildParent',
        related_name='children',
        verbose_name=_("Родители")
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
        verbose_name = _("Ребенок")
        verbose_name_plural = _("Дети")
        ordering = ['fio']
    
    def __str__(self):
        return self.fio
    
    def get_age(self):
        """Calculate child's age"""
        from datetime import date
        today = date.today()
        age = today.year - self.dob.year - (
            (today.month, today.day) < (self.dob.month, self.dob.day)
        )
        return age
    
    def clean(self):
        """Custom validation logic"""
        super().clean()
        
        # Validate age (2-7 years)
        age = self.get_age()
        if age < 2 or age > 7:
            raise models.ValidationError({
                'dob': _('Возраст ребенка должен быть от 2 до 7 лет')
            })
        
        # Validate that child is assigned to a group
        if not self.group:
            raise models.ValidationError({
                'group': _('Ребенок должен быть назначен в группу')
            })
        
        # Validate that child has at least one parent
        if not self.pk or not self.parents.exists():
            # Only check for existing objects or during creation
            pass  # Will be validated when linking parents


class ChildParent(models.Model):
    """
    Through model for the many-to-many relationship between Child and Parent.
    """
    child = models.ForeignKey(
        Child,
        on_delete=models.CASCADE,
        verbose_name=_("Ребенок")
    )
    
    parent = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        verbose_name=_("Родитель")
    )
    
    relation_type = models.CharField(
        max_length=10,
        choices=ParentProfile.RELATION_TYPE_CHOICES,
        verbose_name=_("Родство")
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Дата создания")
    )
    
    class Meta:
        unique_together = ['child', 'parent']
        verbose_name = _("Родитель-Ребенок")
        verbose_name_plural = _("Родители-Дети")
    
    def __str__(self):
        return f"{self.parent.get_full_name()} - {self.child.fio}"