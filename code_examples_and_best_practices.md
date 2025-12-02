# Code Examples and Best Practices for SMARTCARE

## Backend Best Practices

### 1. Django Model Best Practices

#### Model Organization and Naming
```python
# apps/kindergartens/models.py
from django.db import models
from django.core.validators import RegexValidator, MinLengthValidator
from django.utils.translation import gettext_lazy as _
from phonenumber_field.modelfields import PhoneNumberField

class Kindergarten(models.Model):
    """
    Детский сад - основная сущность системы управления
    
    Содержит информацию о детском саде, его лицензии, адресе,
    расписании и других характеристиках.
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
        'users.CustomUser',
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
    
    # Custom manager
    objects = models.Manager()
    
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
            raise ValidationError({
                'license_expiry_date': _(
                    'Срок действия лицензии не может быть в прошлом'
                )
            })
        
        # Validate teaching languages
        valid_languages = ['Uzbek', 'Russian', 'English', 'Karakalpak']
        languages = [lang.strip() for lang in self.teaching_languages.split(',')]
        
        for language in languages:
            if language and language not in valid_languages:
                raise ValidationError({
                    'teaching_languages': _(
                        f'Недопустимый язык: {language}. '
                        f'Допустимые языки: {", ".join(valid_languages)}'
                    )
                })
    
    def save(self, *args, **kwargs):
        """Custom save logic"""
        self.full_clean()  # Run validation
        super().save(*args, **kwargs)
```

#### Custom Model Manager
```python
# apps/kindergartens/managers.py
from django.db import models
from django.utils import timezone

class ActiveKindergartenManager(models.Manager):
    """Manager for active kindergartens only"""
    
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)
    
    def private_kindergartens(self):
        """Get only private kindergartens"""
        return self.get_queryset().filter(type='PRIVATE')
    
    def expiring_licenses(self, days=30):
        """Get kindergartens with licenses expiring soon"""
        from datetime import timedelta
        expiry_date = timezone.now().date() + timedelta(days=days)
        return self.get_queryset().filter(
            license_expiry_date__lte=expiry_date,
            license_expiry_date__gte=timezone.now().date()
        )

class KindergartenManager(models.Manager):
    """Custom manager with additional query methods"""
    
    def get_queryset(self):
        return super().get_queryset().select_related('director')
    
    def with_statistics(self):
        """Get kindergartens with aggregated statistics"""
        return self.get_queryset().annotate(
            groups_count=models.Count('groups'),
            children_count=models.Count('groups__children', distinct=True),
            educators_count=models.Count('groups__educator', distinct=True)
        )
    
    def by_region(self, region):
        """Get kindergartens by region"""
        return self.get_queryset().filter(region=region)
    
    def search(self, query):
        """Search kindergartens by name, city, or region"""
        return self.get_queryset().filter(
            models.Q(name__icontains=query) |
            models.Q(city__icontains=query) |
            models.Q(region__icontains=query)
        )

# Usage in model
class Kindergarten(models.Model):
    # ... existing fields ...
    
    objects = KindergartenManager()
    active = ActiveKindergartenManager()
    
    # ... rest of the model ...
```

### 2. API Best Practices

#### ViewSet with Proper Permissions
```python
# apps/kindergartens/api/views.py
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from django.utils.translation import gettext_lazy as _
from django.db.models import Count, Q
from .models import Kindergarten
from .serializers import KindergartenSerializer, KindergartenCreateSerializer
from apps.users.permissions import (
    IsAdmin, IsDirector, IsEducator, IsParent,
    IsOwnKindergarten, IsOwnGroup, IsOwnChild
)

class KindergartenViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Kindergarten management
    
    Provides CRUD operations with proper permissions and filtering
    """
    
    queryset = Kindergarten.objects.all()
    serializer_class = KindergartenSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]
    filterset_fields = ['type', 'region', 'city', 'is_active']
    search_fields = ['name', 'address__city', 'address__region', 'director__first_name', 'director__last_name']
    ordering_fields = ['name', 'created_at', 'license_expiry_date']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'list':
            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['create']:
            permission_classes = [IsAdmin]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin, IsOwnKindergarten]
        elif self.action == 'retrieve':
            permission_classes = [permissions.IsAuthenticated, IsOwnKindergarten]
        elif self.action == 'statistics':
            permission_classes = [permissions.IsAuthenticated, IsOwnKindergarten]
        else:
            permission_classes = [permissions.IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter queryset based on user role and permissions
        """
        queryset = super().get_queryset()
        user = self.request.user
        
        if user.role == 'ADMIN':
            return queryset
        elif user.role == 'DIRECTOR':
            return queryset.filter(director=user)
        elif user.role == 'EDUCATOR':
            return queryset.filter(groups__educator=user).distinct()
        elif user.role == 'PARENT':
            return queryset.filter(groups__children__parents=user).distinct()
        
        return queryset.none()
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action
        """
        if self.action == 'create':
            return KindergartenCreateSerializer
        return super().get_serializer_class()
    
    def perform_create(self, serializer):
        """
        Custom create logic with validation
        """
        # Check if user is admin
        if self.request.user.role != 'ADMIN':
            raise ValidationError(_("Только администраторы могут создавать детские сады"))
        
        # Validate license number uniqueness
        license_number = serializer.validated_data.get('license_number')
        if Kindergarten.objects.filter(license_number=license_number).exists():
            raise ValidationError(_("Детский сад с таким номером лицензии уже существует"))
        
        serializer.save()
    
    def perform_update(self, serializer):
        """
        Custom update logic
        """
        instance = serializer.save()
        
        # Log the update
        from apps.audit.models import AuditLog
        AuditLog.objects.create(
            user=self.request.user,
            action='UPDATE',
            model_name='kindergarten',
            object_id=instance.id,
            object_repr=str(instance),
            changes=serializer.validated_data
        )
    
    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated, IsOwnKindergarten])
    def statistics(self, request, pk=None):
        """
        Get detailed statistics for a kindergarten
        """
        kindergarten = self.get_object()
        
        stats = {
            'basic': {
                'total_groups': kindergarten.groups.count(),
                'total_children': kindergarten.groups.aggregate(
                    total=Count('children')
                )['total'] or 0,
                'total_educators': kindergarten.groups.values('educator').exclude(educator=None).count(),
                'license_valid': kindergarten.is_license_valid(),
                'days_until_license_expiry': (
                    (kindergarten.license_expiry_date - timezone.now().date()).days
                    if kindergarten.license_expiry_date
                    else None
                )
            },
            'by_group_type': self._get_group_statistics(kindergarten),
            'attendance_summary': self._get_attendance_summary(kindergarten),
            'recent_activity': self._get_recent_activity(kindergarten)
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def search(self, request):
        """
        Advanced search with custom filtering
        """
        query = request.GET.get('q', '')
        region = request.GET.get('region', '')
        city = request.GET.get('city', '')
        type_filter = request.GET.get('type', '')
        
        if not query and not region and not city and not type_filter:
            return Response(
                {'error': _('Необходимо указать хотя бы один параметр поиска')},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset()
        
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(city__icontains=query) |
                Q(region__icontains=query) |
                Q(director__first_name__icontains=query) |
                Q(director__last_name__icontains=query)
            )
        
        if region:
            queryset = queryset.filter(region=region)
        
        if city:
            queryset = queryset.filter(city=city)
        
        if type_filter:
            queryset = queryset.filter(type=type_filter)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def license_expiry_alert(self, request):
        """
        Get kindergartens with expiring licenses (Admin only)
        """
        from datetime import timedelta
        expiry_date = timezone.now().date() + timedelta(days=30)
        
        queryset = self.get_queryset().filter(
            license_expiry_date__lte=expiry_date,
            license_expiry_date__gte=timezone.now().date(),
            is_active=True
        ).order_by('license_expiry_date')
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'kindergartens': serializer.data,
            'alert_threshold_days': 30
        })
    
    def _get_group_statistics(self, kindergarten):
        """Get statistics by group type"""
        from collections import defaultdict
        
        groups = kindergarten.groups.all()
        stats = defaultdict(int)
        
        for group in groups:
            stats[group.type] += group.children.count()
        
        return dict(stats)
    
    def _get_attendance_summary(self, kindergarten):
        """Get attendance summary for the current month"""
        from datetime import date
        from apps.attendance.models import Attendance
        
        today = date.today()
        first_day = today.replace(day=1)
        
        attendance_records = Attendance.objects.filter(
            child__group__kindergarten=kindergarten,
            date__gte=first_day,
            date__lte=today
        )
        
        total_days = attendance_records.values('child', 'date').distinct().count()
        present_days = attendance_records.filter(status='PRESENT').count()
        absent_days = attendance_records.filter(status='ABSENT').count()
        
        return {
            'total_days': total_days,
            'present_days': present_days,
            'absent_days': absent_days,
            'attendance_rate': (present_days / total_days * 100) if total_days > 0 else 0
        }
    
    def _get_recent_activity(self, kindergarten):
        """Get recent activity for kindergarten"""
        from apps.audit.models import AuditLog
        
        recent_logs = AuditLog.objects.filter(
            model_name='kindergarten',
            object_id=kindergarten.id
        ).order_by('-timestamp')[:10]
        
        return [
            {
                'action': log.action,
                'user': log.user.get_full_name() if log.user else 'System',
                'timestamp': log.timestamp,
                'changes': log.changes
            }
            for log in recent_logs
        ]
```

#### Serializer Best Practices
```python
# apps/kindergartens/api/serializers.py
from rest_framework import serializers
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from .models import Kindergarten

class KindergartenBaseSerializer(serializers.ModelSerializer):
    """Base serializer with common fields and validation"""
    
    # Custom field validation
    license_number = serializers.CharField(
        max_length=50,
        validators=[
            RegexValidator(
                regex=r'^LIC-\d{4}-\d{3}$',
                message=_("Номер лицензии должен быть в формате LIC-YYYY-NNN")
            )
        ]
    )
    
    # Read-only fields
    director_name = serializers.SerializerMethodField(read_only=True)
    is_license_valid = serializers.SerializerMethodField(read_only=True)
    children_count = serializers.SerializerMethodField(read_only=True)
    groups_count = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = Kindergarten
        fields = [
            'id', 'name', 'type', 'license_number', 'license_expiry_date',
            'region', 'city', 'district', 'street', 'house', 'landmark',
            'location', 'working_hours', 'meals_count', 'teaching_languages',
            'extra_circles', 'comment', 'is_active', 'director',
            'director_name', 'is_license_valid', 'children_count', 'groups_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def validate_name(self, value):
        """Custom validation for name field"""
        # Check for profanity or inappropriate names
        prohibited_words = ['bad', 'spam', 'test', 'dummy']
        if any(word in value.lower() for word in prohibited_words):
            raise serializers.ValidationError(
                _("Название содержит недопустимые слова")
            )
        return value
    
    def validate_license_number(self, value):
        """Validate license number uniqueness"""
        instance = getattr(self, 'instance', None)
        if instance:
            # For updates, exclude current instance
            if Kindergarten.objects.filter(license_number=value).exclude(pk=instance.pk).exists():
                raise serializers.ValidationError(
                    _("Детский сад с таким номером лицензии уже существует")
                )
        else:
            # For creates
            if Kindergarten.objects.filter(license_number=value).exists():
                raise serializers.ValidationError(
                    _("Детский сад с таким номером лицензии уже существует")
                )
        return value
    
    def validate_teaching_languages(self, value):
        """Validate teaching languages"""
        valid_languages = ['Uzbek', 'Russian', 'English', 'Karakalpak']
        languages = [lang.strip() for lang in value.split(',')]
        
        for language in languages:
            if language and language not in valid_languages:
                raise serializers.ValidationError(
                    _(f'Недопустимый язык: {language}. '
                      f'Допустимые языки: {", ".join(valid_languages)}')
                )
        return value
    
    def get_director_name(self, obj):
        """Get director's full name"""
        if obj.director:
            return f"{obj.director.first_name} {obj.director.last_name}"
        return None
    
    def get_is_license_valid(self, obj):
        """Check if license is valid"""
        return obj.is_license_valid()
    
    def get_children_count(self, obj):
        """Get total children count"""
        return obj.get_children_count()
    
    def get_groups_count(self, obj):
        """Get total groups count"""
        return obj.groups.count()

class KindergartenCreateSerializer(KindergartenBaseSerializer):
    """Serializer for creating kindergartens"""
    
    class Meta(KindergartenBaseSerializer.Meta):
        # Additional validation for creation
        extra_kwargs = {
            'license_number': {'required': True},
            'license_expiry_date': {'required': True},
            'director': {'required': True}
        }
    
    def validate_director(self, value):
        """Validate that director is assigned correctly"""
        if value and value.role != 'DIRECTOR':
            raise serializers.ValidationError(
                _("Пользователь должен иметь роль 'Директор'")
            )
        return value

class KindergartenUpdateSerializer(KindergartenBaseSerializer):
    """Serializer for updating kindergartens"""
    
    class Meta(KindergartenBaseSerializer.Meta):
        # Make some fields read-only during updates
        read_only_fields = KindergartenBaseSerializer.Meta.read_only_fields + [
            'license_number', 'type'
        ]

class KindergartenListSerializer(KindergartenBaseSerializer):
    """Lightweight serializer for list views"""
    
    class Meta(KindergartenBaseSerializer.Meta):
        fields = [
            'id', 'name', 'type', 'region', 'city', 'is_active',
            'director_name', 'children_count', 'groups_count'
        ]

class KindergartenDetailSerializer(KindergartenBaseSerializer):
    """Detailed serializer for single object views"""
    
    # Include related data
    groups = serializers.SerializerMethodField()
    
    class Meta(KindergartenBaseSerializer.Meta):
        fields = KindergartenBaseSerializer.Meta.fields + ['groups']
    
    def get_groups(self, obj):
        """Get groups with basic information"""
        from apps.groups.api.serializers import GroupListSerializer
        groups = obj.groups.all()
        return GroupListSerializer(groups, many=True).data
```

### 3. Frontend Best Practices

#### TypeScript Interfaces and Types
```typescript
// src/types/index.ts
export interface BaseEntity {
    id: number;
    created_at: string;
    updated_at: string;
}

export interface User extends BaseEntity {
    phone_number: string;
    first_name: string;
    last_name: string;
    role: UserRole;
    is_active: boolean;
}

export type UserRole = 'ADMIN' | 'DIRECTOR' | 'EDUCATOR' | 'PARENT';

export interface Address {
    region: string;
    city: string;
    district: string;
    street: string;
    house: string;
    landmark?: string;
}

export interface Kindergarten extends BaseEntity {
    name: string;
    type: KindergartenType;
    license_number: string;
    license_expiry_date: string;
    address: Address;
    location?: string;
    working_hours: string;
    meals_count: number;
    teaching_languages: string;
    extra_circles: string;
    comment?: string;
    is_active: boolean;
    director?: User;
    groups_count: number;
    children_count: number;
    educators_count: number;
}

export type KindergartenType = 'PRIVATE' | 'PPP' | 'FAMILY';

export interface Group extends BaseEntity {
    name: string;
    kindergarten: Kindergarten;
    educator?: User;
    children_count: number;
}

export interface Child extends BaseEntity {
    fio: string;
    gender: Gender;
    dob: string;
    group: Group;
    parents: Parent[];
    attendance_stats?: AttendanceStats;
}

export type Gender = 'M' | 'F';

export interface Parent extends User {
    relation_type: RelationType;
}

export type RelationType = 'FATHER' | 'MOTHER';

export interface AttendanceRecord extends BaseEntity {
    child: Child;
    date: string;
    status: AttendanceStatus;
    reason?: string;
}

export type AttendanceStatus = 'PRESENT' | 'ABSENT' | 'CAME_BEFORE_LUNCH' | 'LEFT_AFTER_LUNCH';

export interface AttendanceStats {
    present_days: number;
    absent_days: number;
    came_before_lunch: number;
    left_after_lunch: number;
}

export interface DailySchedule extends BaseEntity {
    kindergarten: Kindergarten;
    group: Group;
    schedule_type: ScheduleType;
    day_of_week?: number;
    date?: string;
    is_template: boolean;
    details: ScheduleDetail[];
}

export type ScheduleType = 'WEEKDAY' | 'DATE';

export interface ScheduleDetail {
    id: number;
    start_time: string;
    end_time: string;
    activity_name: string;
}

export interface Menu extends BaseEntity {
    kindergarten: Kindergarten;
    group: Group;
    menu_type: MenuType;
    day_of_week?: number;
    date?: string;
    is_template: boolean;
    details: MenuDetail[];
}

export type MenuType = 'WEEKDAY' | 'DATE';

export interface MenuDetail {
    id: number;
    meal_type: MealType;
    dish_names: string;
}

export type MealType = 'BREAKFAST' | 'SNACK' | 'LUNCH' | 'AFTERNOON_SNACK' | 'DINNER';

export interface OnlineApplication extends BaseEntity {
    kindergarten: Kindergarten;
    applicant_fio: string;
    applicant_relation_type: RelationType;
    child_fio: string;
    child_gender: Gender;
    child_dob: string;
    contact_phone: string;
    application_date: string;
    is_read: boolean;
}

// API Response types
export interface ApiResponse<T> {
    count?: number;
    next?: string;
    previous?: string;
    results: T[];
}

export interface PaginationParams {
    page?: number;
    page_size?: number;
    search?: string;
}

// Form types
export interface LoginForm {
    phone_number: string;
    password: string;
}

export interface KindergartenForm {
    name: string;
    type: KindergartenType;
    license_number: string;
    license_expiry_date: string;
    region: string;
    city: string;
    district: string;
    street: string;
    house: string;
    landmark?: string;
    location?: string;
    working_hours: string;
    meals_count: number;
    teaching_languages: string;
    extra_circles: string;
    comment?: string;
    is_active: boolean;
    director?: number;
}

// State types
export interface AuthState {
    user: User | null;
    isAuthenticated: boolean;
    loading: boolean;
    error: string | null;
}

export interface UIState {
    language: 'ru' | 'uz';
    theme: 'light' | 'dark';
    loading: boolean;
    notifications: Notification[];
}

export interface DataState {
    kindergartens: Kindergarten[];
    children: Child[];
    attendance: AttendanceRecord[];
    schedules: DailySchedule[];
    menus: Menu[];
    loading: {
        kindergartens: boolean;
        children: boolean;
        attendance: boolean;
    };
}
```

#### Custom Hooks
```typescript
// src/hooks/useAuth.ts
import { useDispatch, useSelector } from 'react-redux';
import { AppDispatch, RootState } from '../store';
import { login as loginAction, logout as logoutAction } from '../store/slices/authSlice';
import { api } from '../services/api';
import { LoginForm } from '../types';

export const useAuth = () => {
    const dispatch = useDispatch<AppDispatch>();
    const { user, isAuthenticated, loading, error } = useSelector(
        (state: RootState) => state.auth
    );
    
    const login = async (credentials: LoginForm) => {
        try {
            const response = await api.auth.login(credentials);
            const { access_token, refresh_token, user } = response.data;
            
            // Store tokens
            localStorage.setItem('access_token', access_token);
            localStorage.setItem('refresh_token', refresh_token);
            
            // Dispatch login action
            dispatch(loginAction(user));
            
            return { success: true };
        } catch (error: any) {
            const errorMessage = error.response?.data?.error || 'Ошибка входа';
            dispatch({ type: 'auth/loginFailure', payload: errorMessage });
            return { success: false, error: errorMessage };
        }
    };
    
    const logout = async () => {
        try {
            const refreshToken = localStorage.getItem('refresh_token');
            if (refreshToken) {
                await api.auth.logout({ refresh_token: refreshToken });
            }
        } catch (error) {
            console.error('Logout error:', error);
        } finally {
            // Clear tokens and state
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            dispatch(logoutAction());
        }
    };
    
    const refreshToken = async () => {
        try {
            const refreshToken = localStorage.getItem('refresh_token');
            if (!refreshToken) return false;
            
            const response = await api.auth.refreshToken({ refresh_token: refreshToken });
            const { access_token } = response.data;
            
            localStorage.setItem('access_token', access_token);
            return true;
        } catch (error) {
            logout();
            return false;
        }
    };
    
    return {
        user,
        isAuthenticated,
        loading,
        error,
        login,
        logout,
        refreshToken
    };
};

// src/hooks/usePermissions.ts
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { UserRole } from '../types';

export const usePermissions = () => {
    const { user } = useSelector((state: RootState) => state.auth);
    
    const hasRole = (roles: UserRole[]) => {
        if (!user) return false;
        return roles.includes(user.role as UserRole);
    };
    
    const hasPermission = (permission: string, resource?: any) => {
        if (!user) return false;
        
        // Admin has all permissions
        if (user.role === 'ADMIN') return true;
        
        // Define permissions based on role
        const permissions = {
            DIRECTOR: [
                'view:kindergarten',
                'view:groups',
                'view:children',
                'manage:attendance'
            ],
            EDUCATOR: [
                'view:own_groups',
                'manage:attendance',
                'view:children'
            ],
            PARENT: [
                'view:own_children',
                'view:attendance'
            ]
        };
        
        const userPermissions = permissions[user.role as UserRole] || [];
        return userPermissions.includes(permission);
    };
    
    const canViewKindergarten = (kindergartenId?: number) => {
        if (!user) return false;
        if (user.role === 'ADMIN') return true;
        
        // For Director: check if they manage this kindergarten
        if (user.role === 'DIRECTOR') {
            // This would need to be implemented based on your data structure
            return true; // Simplified for example
        }
        
        return false;
    };
    
    return {
        hasRole,
        hasPermission,
        canViewKindergarten
    };
};

// src/hooks/useApi.ts
import { useState, useCallback } from 'react';
import { AxiosResponse } from 'axios';

export const useApi = <T>() => {
    const [data, setData] = useState<T | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    
    const execute = useCallback(async (apiCall: Promise<AxiosResponse<T>>) => {
        setLoading(true);
        setError(null);
        
        try {
            const response = await apiCall;
            setData(response.data);
            return { success: true, data: response.data };
        } catch (err: any) {
            const errorMessage = err.response?.data?.error || 'Произошла ошибка';
            setError(errorMessage);
            return { success: false, error: errorMessage };
        } finally {
            setLoading(false);
        }
    }, []);
    
    const reset = useCallback(() => {
        setData(null);
        setError(null);
        setLoading(false);
    }, []);
    
    return {
        data,
        loading,
        error,
        execute,
        reset
    };
};
```

#### API Service with Interceptors
```typescript
// src/services/api.ts
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { store } from '../store';
import { logout } from '../store/slices/authSlice';

const createApiInstance = (): AxiosInstance => {
    const api = axios.create({
        baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
        headers: {
            'Content-Type': 'application/json',
        },
        timeout: 10000,
    });

    // Request interceptor for auth tokens
    api.interceptors.request.use(
        (config) => {
            const token = localStorage.getItem('access_token');
            if (token) {
                config.headers.Authorization = `Bearer ${token}`;
            }
            return config;
        },
        (error) => {
            return Promise.reject(error);
        }
    );

    // Response interceptor for token refresh and error handling
    api.interceptors.response.use(
        (response: AxiosResponse) => response,
        async (error) => {
            const originalRequest = error.config;

            // If request was unauthorized and we haven't already tried to refresh
            if (error.response?.status === 401 && !originalRequest._retry) {
                originalRequest._retry = true;

                try {
                    const refreshToken = localStorage.getItem('refresh_token');
                    if (refreshToken) {
                        const refreshResponse = await axios.post(
                            `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'}/auth/refresh/`,
                            { refresh_token: refreshToken }
                        );

                        const { access_token } = refreshResponse.data;
                        localStorage.setItem('access_token', access_token);

                        // Retry the original request
                        originalRequest.headers.Authorization = `Bearer ${access_token}`;
                        return axios.request(originalRequest);
                    }
                } catch (refreshError) {
                    // Refresh failed, logout user
                    store.dispatch(logout());
                    window.location.href = '/login';
                    return Promise.reject(refreshError);
                }
            }

            // Handle other errors
            if (error.response?.status >= 500) {
                console.error('Server error:', error.response?.data);
            }

            return Promise.reject(error);
        }
    );

    return api;
};

export const api = createApiInstance();

// API endpoints
export const authAPI = {
    login: (credentials: { phone_number: string; password: string }) =>
        api.post('/auth/login/', credentials),
    
    logout: (refreshToken: { refresh_token: string }) =>
        api.post('/auth/logout/', refreshToken),
    
    refreshToken: (refreshToken: { refresh_token: string }) =>
        api.post('/auth/refresh/', refreshToken),
    
    forgotPassword: (phoneNumber: { phone_number: string }) =>
        api.post('/auth/forgot-password/', phoneNumber),
    
    resetPassword: (data: { phone_number: string; new_password: string; confirm_password: string }) =>
        api.post('/auth/reset-password/', data),
};

export const kindergartenAPI = {
    getAll: (params?: any) => api.get('/kindergartens/', { params }),
    getById: (id: number) => api.get(`/kindergartens/${id}/`),
    create: (data: any) => api.post('/kindergartens/', data),
    update: (id: number, data: any) => api.put(`/kindergartens/${id}/`, data),
    delete: (id: number) => api.delete(`/kindergartens/${id}/`),
    statistics: (id: number) => api.get(`/kindergartens/${id}/statistics/`),
    search: (params: any) => api.get('/kindergartens/search/', { params }),
};

export const childAPI = {
    getAll: (params?: any) => api.get('/children/', { params }),
    getById: (id: number) => api.get(`/children/${id}/`),
    create: (data: any) => api.post('/children/', data),
    update: (id: number, data: any) => api.put(`/children/${id}/`, data),
    delete: (id: number) => api.delete(`/children/${id}/`),
};

export const attendanceAPI = {
    get: (params?: any) => api.get('/attendance/', { params }),
    create: (data: any) => api.post('/attendance/', data),
    update: (id: number, data: any) => api.put(`/attendance/${id}/`, data),
    bulkMark: (data: any) => api.post('/attendance/bulk_mark/', data),
};

// Type-safe API wrapper
export const createApiService = <T>() => {
    return {
        get: (url: string, config?: AxiosRequestConfig) =>
            api.get<T>(url, config),
        
        post: (url: string, data?: any, config?: AxiosRequestConfig) =>
            api.post<T>(url, data, config),
        
        put: (url: string, data?: any, config?: AxiosRequestConfig) =>
            api.put<T>(url, data, config),
        
        delete: (url: string, config?: AxiosRequestConfig) =>
            api.delete<T>(url, config),
    };
};
```

#### Redux Store with RTK
```typescript
// src/store/slices/authSlice.ts
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { authAPI } from '../../services/api';
import { User } from '../../types';

interface AuthState {
    user: User | null;
    isAuthenticated: boolean;
    loading: boolean;
    error: string | null;
}

const initialState: AuthState = {
    user: null,
    isAuthenticated: false,
    loading: false,
    error: null,
};

export const login = createAsyncThunk(
    'auth/login',
    async (credentials: { phone_number: string; password: string }, { rejectWithValue }) => {
        try {
            const response = await authAPI.login(credentials);
            const { access_token, refresh_token, user } = response.data;
            
            localStorage.setItem('access_token', access_token);
            localStorage.setItem('refresh_token', refresh_token);
            
            return user;
        } catch (error: any) {
            return rejectWithValue(error.response?.data?.error || 'Ошибка входа');
        }
    }
);

export const logout = createAsyncThunk(
    'auth/logout',
    async (_, { dispatch }) => {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
            try {
                await authAPI.logout({ refresh_token: refreshToken });
            } catch (error) {
                console.error('Logout error:', error);
            }
        }
        
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        
        dispatch(resetAuth());
    }
);

const authSlice = createSlice({
    name: 'auth',
    initialState,
    reducers: {
        resetAuth: (state) => {
            state.user = null;
            state.isAuthenticated = false;
            state.loading = false;
            state.error = null;
        },
        setUser: (state, action) => {
            state.user = action.payload;
            state.isAuthenticated = true;
            state.loading = false;
            state.error = null;
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(login.pending, (state) => {
                state.loading = true;
                state.error = null;
            })
            .addCase(login.fulfilled, (state, action) => {
                state.loading = false;
                state.isAuthenticated = true;
                state.user = action.payload;
            })
            .addCase(login.rejected, (state, action) => {
                state.loading = false;
                state.error = action.payload as string;
                state.isAuthenticated = false;
                state.user = null;
            })
            .addCase(logout.fulfilled, (state) => {
                state.user = null;
                state.isAuthenticated = false;
                state.loading = false;
                state.error = null;
            });
    },
});

export const { resetAuth, setUser } = authSlice.actions;
export default authSlice.reducer;
```

This comprehensive collection of code examples and best practices provides a solid foundation for developing the SMARTCARE application with proper architecture, security, and maintainability.