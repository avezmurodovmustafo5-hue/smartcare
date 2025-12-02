# Security and Data Validation for SMARTCARE

## Security Overview

```mermaid
graph TB
    subgraph "Security Layers"
        A[Network Security]
        B[Authentication]
        C[Authorization]
        D[Data Validation]
        E[Input Sanitization]
        F[Output Encoding]
        G[Audit Logging]
    end
    
    subgraph "Threat Protection"
        H[CSRF Protection]
        I[XSS Prevention]
        J[SQL Injection Prevention]
        K[Rate Limiting]
        L[Data Encryption]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    H --> D
    I --> E
    J --> D
    K --> B
    L --> D
```

## Authentication Security

### 1. Phone Number Authentication

#### Phone Number Validation
```python
import re
from django.core.exceptions import ValidationError

def validate_phone_number(value):
    """
    Validate Uzbekistan phone number format
    Format: +998XXYYYYYYY
    """
    pattern = r'^\+998\d{9}$'
    
    if not re.match(pattern, value):
        raise ValidationError(
            _('Invalid phone number format. Use +998XXYYYYYYY'),
            code='invalid_phone_format'
        )
    
    # Check if number is from Uzbekistan
    if not value.startswith('+998'):
        raise ValidationError(
            _('Phone number must be from Uzbekistan (+998)'),
            code='invalid_country_code'
        )

class CustomUserManager(BaseUserManager):
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError(_('Phone number is required'))
        
        # Normalize phone number
        phone_number = self.normalize_phone(phone_number)
        
        # Validate phone number
        validate_phone_number(phone_number)
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def normalize_phone(self, phone_number):
        """Normalize phone number to standard format"""
        # Remove all spaces and dashes
        phone_number = re.sub(r'[\s\-]', '', phone_number)
        
        # Ensure +998 prefix
        if not phone_number.startswith('+998'):
            if phone_number.startswith('998'):
                phone_number = '+' + phone_number
            elif phone_number.startswith('8'):
                phone_number = '+998' + phone_number[1:]
            else:
                phone_number = '+998' + phone_number
        
        return phone_number
```

#### Password Security
```python
from django.contrib.auth.password_validation import (
    MinimumLengthValidator,
    CommonPasswordValidator,
    NumericPasswordValidator,
    UserAttributeSimilarityValidator
)

# settings.py
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
        'OPTIONS': {
            'user_attributes': ['phone_number', 'first_name', 'last_name'],
            'max_similarity': 0.7,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
    {
        'NAME': 'apps.users.validators.ComplexPasswordValidator',
    }
]

# Custom password validator
class ComplexPasswordValidator:
    def validate(self, password, user=None):
        errors = []
        
        # Check for uppercase letter
        if not re.search(r'[A-Z]', password):
            errors.append(_('Password must contain at least one uppercase letter'))
        
        # Check for lowercase letter
        if not re.search(r'[a-z]', password):
            errors.append(_('Password must contain at least one lowercase letter'))
        
        # Check for digit
        if not re.search(r'\d', password):
            errors.append(_('Password must contain at least one digit'))
        
        # Check for special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append(_('Password must contain at least one special character'))
        
        if errors:
            raise ValidationError(errors, code='password_complexity')
    
    def get_help_text(self):
        return _(
            'Your password must contain at least: '
            'one uppercase letter, one lowercase letter, '
            'one digit, and one special character.'
        )
```

### 2. JWT Authentication Security

#### JWT Configuration
```python
# settings.py
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': False,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': None,
    'JWK_URL': None,
    'LEEWAY': 0,
    
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
    
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'TOKEN_USER_CLASS': 'rest_framework_simplejwt.models.TokenUser',
    
    'JTI_CLAIM': 'jti',
    
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(minutes=60),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=1),
}

# Custom JWT serializer
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    phone_number = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    
    def validate(self, attrs):
        authenticate_kwargs = {
            self.username_field: attrs[getattr(self, self.username_field)],
            'password': attrs['password'],
        }
        
        try:
            authenticate_kwargs['request'] = self.context['request']
        except KeyError:
            pass
        
        self.user = authenticate(**authenticate_kwargs)
        
        # Check if user is active
        if self.user and not self.user.is_active:
            raise serializers.ValidationError(
                _('Account is deactivated'),
                code='account_deactivated'
            )
        
        # Check if user has role
        if self.user and not self.user.role:
            raise serializers.ValidationError(
                _('User role is not assigned'),
                code='no_role_assigned'
            )
        
        # The default result (access/refresh tokens)
        data = super().validate(attrs)
        
        # Custom data
        data.update({
            'user': {
                'id': self.user.id,
                'phone_number': self.user.phone_number,
                'first_name': self.user.first_name,
                'last_name': self.user.last_name,
                'role': self.user.role,
            }
        })
        
        return data
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['phone_number'] = user.phone_number
        token['role'] = user.role
        token['is_active'] = user.is_active
        
        return token
```

#### Token Blacklisting
```python
# Custom blacklist view
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

class LogoutView(APIView):
    permission_classes = (IsAuthenticated,)
    
    def post(self, request):
        try:
            refresh_token = request.data["refresh_token"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response(status=status.HTTP_400_BAD_REQUEST)
```

## Authorization System

### 1. Role-Based Access Control (RBAC)

#### Custom Permissions
```python
from rest_framework.permissions import BasePermission

class IsAdmin(BasePermission):
    """Allow access only to admin users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'ADMIN')

class IsDirector(BasePermission):
    """Allow access only to director users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'DIRECTOR')

class IsEducator(BasePermission):
    """Allow access only to educator users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'EDUCATOR')

class IsParent(BasePermission):
    """Allow access only to parent users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'PARENT')

class IsOwnKindergarten(BasePermission):
    """Allow access only to users of their own kindergarten."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if hasattr(obj, 'kindergarten'):
            return obj.kindergarten.director == request.user
        
        if hasattr(obj, 'group') and hasattr(obj.group, 'kindergarten'):
            return obj.group.kindergarten.director == request.user
        
        return False

class IsOwnGroup(BasePermission):
    """Allow access only to users of their own groups."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if request.user.role == 'DIRECTOR':
            return obj.kindergarten.director == request.user
        
        if request.user.role == 'EDUCATOR':
            return obj.educator == request.user
        
        return False

class IsOwnChild(BasePermission):
    """Allow access only to parents of their own children."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if request.user.role == 'PARENT':
            return obj.parents.filter(id=request.user.id).exists()
        
        return False
```

#### Permission Mixins
```python
class AdminRequiredMixin:
    permission_classes = [IsAdmin]

class DirectorRequiredMixin:
    permission_classes = [IsDirector]

class EducatorRequiredMixin:
    permission_classes = [IsEducator]

class ParentRequiredMixin:
    permission_classes = [IsParent]

class KindergartenPermissionMixin:
    """Mixin for kindergarten-based permissions."""
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        if self.request.user.role == 'ADMIN':
            return queryset
        
        if self.request.user.role == 'DIRECTOR':
            return queryset.filter(
                kindergarten__director=self.request.user
            )
        
        if self.request.user.role == 'EDUCATOR':
            return queryset.filter(
                group__educator=self.request.user
            )
        
        if self.request.user.role == 'PARENT':
            return queryset.filter(
                child__parents=self.request.user
            )
        
        return queryset.none()

class ObjectPermissionMixin:
    """Mixin for object-level permissions."""
    
    def get_object(self):
        obj = super().get_object()
        
        # Apply permission checks based on user role
        if hasattr(obj, 'kindergarten'):
            if self.request.user.role == 'DIRECTOR':
                if obj.kindergarten.director != self.request.user:
                    raise PermissionDenied
                    
            elif self.request.user.role == 'EDUCATOR':
                if obj.group.educator != self.request.user:
                    raise PermissionDenied
        
        return obj
```

## Data Validation

### 1. Model Validation

#### Custom Model Validators
```python
from django.core.exceptions import ValidationError
from django.db import models
from datetime import date, datetime

def validate_age(value):
    """Validate child age (2-7 years)."""
    today = date.today()
    age = today.year - value.year - (
        (today.month, today.day) < (value.month, value.day)
    )
    
    if age < 2 or age > 7:
        raise ValidationError(
            _('Child age must be between 2 and 7 years'),
            code='invalid_age'
        )

def validate_license_expiry(value):
    """Validate license expiry date."""
    if value <= date.today():
        raise ValidationError(
            _('License expiry date must be in the future'),
            code='invalid_expiry_date'
        )

def validate_meals_count(value):
    """Validate meals count based on kindergarten setting."""
    if value < 1 or value > 5:
        raise ValidationError(
            _('Meals count must be between 1 and 5'),
            code='invalid_meals_count'
        )

class Kindergarten(models.Model):
    # ... other fields ...
    
    license_expiry_date = models.DateField(
        validators=[validate_license_expiry]
    )
    meals_count = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)],
        default=3,
        validators=[validate_meals_count]
    )
    
    def clean(self):
        super().clean()
        
        # Custom validation logic
        if self.type == 'PRIVATE' and not self.license_number:
            raise ValidationError({
                'license_number': _('License number is required for private kindergartens')
            })
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['license_number'],
                name='unique_license_number'
            )
        ]

class Child(models.Model):
    # ... other fields ...
    
    dob = models.DateField(
        validators=[validate_age]
    )
    
    def clean(self):
        super().clean()
        
        # Validate that child is assigned to a group
        if not self.group:
            raise ValidationError({
                'group': _('Child must be assigned to a group')
            })
        
        # Validate that child has at least one parent
        if not hasattr(self, '_state') or not self._state.adding:
            # Only check for existing objects
            if not self.parents.exists():
                raise ValidationError(_('Child must have at least one parent'))

class Attendance(models.Model):
    # ... other fields ...
    
    def clean(self):
        super().clean()
        
        # Validate date is not in the future
        if self.date > date.today():
            raise ValidationError({
                'date': _('Attendance date cannot be in the future')
            })
        
        # Validate unique constraint manually (for better error messages)
        if Attendance.objects.filter(
            child=self.child, 
            date=self.date
        ).exclude(pk=self.pk).exists():
            raise ValidationError({
                '__all__': _('Attendance record for this child and date already exists')
            })
```

### 2. API Validation

#### Serializer Validation
```python
from rest_framework import serializers
from django.core.validators import RegexValidator
import re

class PhoneValidator(RegexValidator):
    regex = r'^\+998\d{9}$'
    message = _('Enter a valid Uzbekistan phone number (+998XXXXXXXXX)')

class CustomUserSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(
        validators=[PhoneValidator()]
    )
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = CustomUser
        fields = ['id', 'phone_number', 'password', 'first_name', 'last_name', 'role']
    
    def validate_phone_number(self, value):
        # Normalize phone number
        value = re.sub(r'[\s\-]', '', value)
        
        # Check uniqueness
        if CustomUser.objects.filter(phone_number=value).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError(_('Phone number already exists'))
        
        return value
    
    def validate_role(self, value):
        if value not in ['ADMIN', 'DIRECTOR', 'EDUCATOR', 'PARENT']:
            raise serializers.ValidationError(_('Invalid role'))
        return value
    
    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            phone_number=validated_data['phone_number'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            role=validated_data['role']
        )
        return user

class KindergartenSerializer(serializers.ModelSerializer):
    director_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Kindergarten
        fields = '__all__'
    
    def validate_name(self, value):
        # Check for profanity or inappropriate names
        prohibited_words = ['bad', 'inappropriate', 'spam']
        if any(word in value.lower() for word in prohibited_words):
            raise serializers.ValidationError(_('Kindergarten name contains inappropriate words'))
        return value
    
    def validate_teaching_languages(self, value):
        # Validate language format
        languages = [lang.strip() for lang in value.split(',')]
        valid_languages = ['Uzbek', 'Russian', 'English', 'Karakalpak']
        
        for language in languages:
            if language not in valid_languages:
                raise serializers.ValidationError(
                    _(f'Invalid language: {language}')
                )
        return value
    
    def get_director_name(self, obj):
        if obj.director:
            return f"{obj.director.first_name} {obj.director.last_name}"
        return None

class OnlineApplicationSerializer(serializers.ModelSerializer):
    captcha = serializers.CharField(write_only=True)
    
    class Meta:
        model = OnlineApplication
        fields = '__all__'
        read_only_fields = ['application_date', 'is_read']
    
    def validate_captcha(self, value):
        # Simple captcha validation
        if value.lower() != 'smartcare':
            raise serializers.ValidationError(_('Invalid captcha'))
        return value
    
    def validate_child_dob(self, value):
        # Validate child age for application
        today = date.today()
        age = today.year - value.year - (
            (today.month, today.day) < (value.month, value.day)
        )
        
        if age < 1 or age > 8:
            raise serializers.ValidationError(
                _('Child must be between 1 and 8 years old for application')
            )
        return value
    
    def validate_contact_phone(self, value):
        validator = PhoneValidator()
        return validator(value)

class AttendanceSerializer(serializers.ModelSerializer):
    child_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Attendance
        fields = '__all__'
    
    def validate(self, data):
        child = data.get('child')
        date = data.get('date')
        status = data.get('status')
        
        # Check if child exists in educator's groups
        request = self.context.get('request')
        if request and request.user.role == 'EDUCATOR':
            if not child.group.educator == request.user:
                raise serializers.ValidationError(
                    _('You can only mark attendance for your own groups')
                )
        
        # Validate status-specific requirements
        if status == 'ABSENT' and not data.get('reason'):
            raise serializers.ValidationError({
                'reason': _('Reason is required for absent status')
            })
        
        return data
    
    def get_child_name(self, obj):
        return obj.child.fio
```

### 3. Input Sanitization

#### XSS Prevention
```python
from django.utils.html import escape, strip_tags
from django.core.exceptions import ValidationError

def sanitize_html(value):
    """Remove potentially dangerous HTML tags."""
    allowed_tags = ['b', 'i', 'u', 'em', 'strong', 'p', 'br']
    return strip_tags(value, allowed_tags=allowed_tags)

class SafeCharField(models.CharField):
    """Custom field that automatically sanitizes HTML."""
    
    def clean(self, value):
        value = super().clean(value)
        if value:
            value = sanitize_html(value)
        return value

class SafeTextField(models.TextField):
    """Custom field that automatically sanitizes HTML."""
    
    def clean(self, value):
        value = super().clean(value)
        if value:
            value = sanitize_html(value)
        return value

# Usage in models
class Kindergarten(models.Model):
    name = SafeCharField(max_length=200)
    comment = SafeTextField(blank=True)
    extra_circles = SafeTextField(blank=True)
```

#### SQL Injection Prevention
```python
from django.db.models import Q
from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector

class SafeQuerySet(models.QuerySet):
    """Custom queryset with safe filtering methods."""
    
    def safe_filter(self, **kwargs):
        """Safe filtering that prevents SQL injection."""
        safe_kwargs = {}
        
        for key, value in kwargs.items():
            # Only allow safe field lookups
            if '__' in key:
                field_name, lookup = key.split('__', 1)
                if lookup not in ['exact', 'icontains', 'istartswith', 'iendswith']:
                    continue
            else:
                field_name = key
            
            # Validate field exists in model
            if hasattr(self.model, field_name):
                safe_kwargs[key] = value
        
        return self.filter(**safe_kwargs)
    
    def safe_search(self, query):
        """Safe full-text search."""
        if not query or len(query.strip()) < 3:
            return self.none()
        
        # Escape special characters
        query = escape(query.strip())
        
        # Use Django's built-in search
        vector = SearchVector('name', 'comment')
        search_query = SearchQuery(query)
        
        return self.annotate(
            rank=SearchRank(vector, search_query)
        ).filter(rank__gte=0.1).order_by('-rank')

# Usage
class KindergartenManager(models.Manager):
    def get_queryset(self):
        return SafeQuerySet(self.model, using=self._db)
    
    def search(self, query):
        return self.get_queryset().safe_search(query)

class Kindergarten(models.Model):
    objects = KindergartenManager()
    
    # ... other fields ...
```

## Security Headers

### Django Security Middleware
```python
# settings.py
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # ... other middleware ...
]

# Security settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_SECONDS = 31536000
SECURE_REDIRECT_EXEMPT = []
SECURE_REFERRER_POLICY = 'same-origin'
SECURE_SSL_REDIRECT = False  # Set to True in production with HTTPS
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
CSRF_COOKIE_SECURE = False  # Set to True in production with HTTPS

# CORS settings (if using CORS)
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    "https://yourdomain.com",
    "https://www.yourdomain.com",
]

# Content Security Policy
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'", "'unsafe-inline'")
CSP_STYLE_SRC = ("'self'", "'unsafe-inline'")
CSP_IMG_SRC = ("'self'", "data:", "https:")
CSP_FONT_SRC = ("'self'",)
```

### Custom Security Headers Middleware
```python
class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Add security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'same-origin'
        
        return response
```

## Rate Limiting

### Django REST Framework Throttling
```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
        'login': '5/minute',
        'password_reset': '3/hour',
    },
}

# Custom throttle classes
from rest_framework.throttling import UserRateThrottle

class LoginThrottle(UserRateThrottle):
    scope = 'login'

class PasswordResetThrottle(UserRateThrottle):
    scope = 'password_reset'

class RoleBasedThrottle(UserRateThrottle):
    """Different rates based on user role."""
    
    def parse_rate(self, rate):
        if self.user and self.user.role:
            role_rates = {
                'ADMIN': '2000/hour',
                'DIRECTOR': '1000/hour',
                'EDUCATOR': '500/hour',
                'PARENT': '300/hour',
            }
            rate = role_rates.get(self.user.role, rate)
        
        return super().parse_rate(rate)

# Usage in views
class LoginView(APIView):
    throttle_classes = [LoginThrottle]
    
    def post(self, request):
        # Login logic
        pass

class PasswordResetView(APIView):
    throttle_classes = [PasswordResetThrottle]
    
    def post(self, request):
        # Password reset logic
        pass
```

## Audit Logging

### Custom Audit Logger
```python
import logging
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType

# Configure audit logger
audit_logger = logging.getLogger('audit')

class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('ACCESS', 'Access'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100, blank=True)
    object_id = models.IntegerField(null=True, blank=True)
    object_repr = models.CharField(max_length=200, blank=True)
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-timestamp']

# Audit middleware
class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Log request
        self.log_request(request)
        
        response = self.get_response(request)
        
        # Log response
        self.log_response(request, response)
        
        return response
    
    def log_request(self, request):
        if request.user.is_authenticated:
            AuditLog.objects.create(
                user=request.user,
                action='ACCESS',
                model_name=request.resolver_match.view_name if request.resolver_match else '',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                object_repr=request.path
            )
    
    def log_response(self, request, response):
        # Log failed login attempts
        if request.path.endswith('/api/auth/login/') and response.status_code != 200:
            AuditLog.objects.create(
                action='LOGIN',
                model_name='auth',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                object_repr='Failed login attempt',
                changes={'status_code': response.status_code}
            )
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

# Model signal handlers for audit logging
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

@receiver(post_save)
def log_model_save(sender, instance, created, **kwargs):
    if hasattr(instance, '_meta') and not created:
        # Log updates
        AuditLog.objects.create(
            user=get_current_user(),
            action='UPDATE',
            model_name=instance._meta.model_name,
            object_id=instance.pk,
            object_repr=str(instance),
            changes=get_model_changes(instance)
        )

@receiver(post_delete)
def log_model_delete(sender, instance, **kwargs):
    AuditLog.objects.create(
        user=get_current_user(),
        action='DELETE',
        model_name=instance._meta.model_name,
        object_id=instance.pk,
        object_repr=str(instance)
    )

def get_current_user():
    # Get current user from request context
    # This is a simplified version
    import threading
    return getattr(threading.local(), 'current_user', None)

def get_model_changes(instance):
    # Get field changes for audit log
    # This would need to be implemented based on your needs
    return {}
```

## Data Encryption

### Field-Level Encryption
```python
from cryptography.fernet import Fernet
from django.conf import settings
import base64

# Generate encryption key (store securely)
# FERNET_KEY = Fernet.generate_key()

class EncryptedField(models.TextField):
    """Field that encrypts data before storing in database."""
    
    def __init__(self, *args, **kwargs):
        self.cipher_suite = Fernet(settings.FERNET_KEY)
        super().__init__(*args, **kwargs)
    
    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        try:
            decrypted_value = self.cipher_suite.decrypt(value.encode()).decode()
            return decrypted_value
        except Exception:
            return value
    
    def to_python(self, value):
        if isinstance(value, str):
            return value
        if value is None:
            return value
        return value
    
    def get_prep_value(self, value):
        if value is None:
            return value
        try:
            encrypted_value = self.cipher_suite.encrypt(value.encode())
            return base64.b64encode(encrypted_value).decode()
        except Exception:
            return value

# Usage
class ParentProfile(models.Model):
    # ... other fields ...
    
    # Encrypt sensitive information
    encrypted_phone = EncryptedField(blank=True)
    encrypted_email = EncryptedField(blank=True)
```

## Security Testing

### Security Test Cases
```python
from django.test import TestCase
from django.test.client import Client
from django.contrib.auth import get_user_model

User = get_user_model()

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(
            phone_number='+998901234567',
            password='TestPass123!',
            role='ADMIN'
        )
    
    def test_password_complexity(self):
        """Test password complexity requirements."""
        response = self.client.post('/api/auth/login/', {
            'phone_number': '+998901234567',
            'password': '123'
        })
        self.assertEqual(response.status_code, 400)
    
    def test_phone_number_validation(self):
        """Test phone number format validation."""
        response = self.client.post('/api/auth/login/', {
            'phone_number': 'invalid_phone',
            'password': 'TestPass123!'
        })
        self.assertEqual(response.status_code, 400)
    
    def test_csrf_protection(self):
        """Test CSRF protection on sensitive endpoints."""
        response = self.client.post('/api/kindergartens/', {
            'name': 'Test Kindergarten'
        })
        self.assertEqual(response.status_code, 403)  # CSRF required
    
    def test_rate_limiting(self):
        """Test rate limiting on login endpoint."""
        for _ in range(6):  # Exceed limit of 5/minute
            response = self.client.post('/api/auth/login/', {
                'phone_number': '+998901234567',
                'password': 'wrong_password'
            })
        
        # Should be rate limited
        self.assertEqual(response.status_code, 429)
    
    def test_authorization(self):
        """Test role-based authorization."""
        # Login as educator
        educator = User.objects.create_user(
            phone_number='+998907654321',
            password='TestPass123!',
            role='EDUCATOR'
        )
        
        self.client.login(phone_number='+998907654321', password='TestPass123!')
        
        # Try to access admin endpoint
        response = self.client.get('/api/kindergartens/')
        self.assertEqual(response.status_code, 403)
```

This comprehensive security and validation system ensures that the SMARTCARE application is protected against common web vulnerabilities while maintaining data integrity and user privacy.