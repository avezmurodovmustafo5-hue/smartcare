from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from phonenumber_field.modelfields import PhoneNumberField


class CustomUserManager(BaseUserManager):
    """
    Custom manager for CustomUser model to handle user creation.
    """
    def create_user(self, phone_number, password=None, **extra_fields):
        """
        Create and return a regular user with a phone number and password.
        """
        if not phone_number:
            raise ValueError(_('Phone number is required'))
        
        phone_number = self.normalize_phone(phone_number)
        validate_phone_number(phone_number)
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        """
        Create and return a superuser with a phone number and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        if extra_fields.get('role') != 'ADMIN':
            raise ValueError(_('Superuser must have role=ADMIN.'))

        return self.create_user(phone_number, password, **extra_fields)

    def normalize_phone(self, phone_number):
        """
        Normalize phone number to standard format.
        """
        # Remove all spaces and dashes
        phone_number = phone_number.replace(' ', '').replace('-', '')
        
        # Ensure +998 prefix
        if not phone_number.startswith('+998'):
            if phone_number.startswith('998'):
                phone_number = '+' + phone_number
            elif phone_number.startswith('8'):
                phone_number = '+998' + phone_number[1:]
            else:
                phone_number = '+998' + phone_number
        
        return phone_number


def validate_phone_number(value):
    """
    Validate Uzbekistan phone number format.
    Format: +998XXYYYYYYY
    """
    import re
    pattern = r'^\+998\d{9}$'
    
    if not re.match(pattern, value):
        raise models.ValidationError(
            _('Invalid phone number format. Use +998XXYYYYYYY'),
            code='invalid_phone_format'
        )
    
    # Check if number is from Uzbekistan
    if not value.startswith('+998'):
        raise models.ValidationError(
            _('Phone number must be from Uzbekistan (+998)'),
            code='invalid_country_code'
        )


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model that uses phone number as the unique identifier instead of username.
    """
    ROLE_CHOICES = [
        ('ADMIN', _('Admin')),
        ('DIRECTOR', _('Director')),
        ('EDUCATOR', _('Educator')),
        ('PARENT', _('Parent')),
    ]
    
    phone_number = PhoneNumberField(
        unique=True,
        verbose_name=_("Phone number"),
        help_text=_("Phone number in format: +998XXYYYYYYY")
    )
    first_name = models.CharField(
        max_length=30,
        verbose_name=_("First name")
    )
    last_name = models.CharField(
        max_length=30,
        verbose_name=_("Last name")
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        verbose_name=_("Role"),
        help_text=_("User role in the system")
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Active"),
        help_text=_("Designates whether this user should be treated as active.")
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name=_("Staff status"),
        help_text=_("Designates whether the user can log into this admin site.")
    )
    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Date joined")
    )
    last_login = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Last login")
    )
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'role']
    
    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']
    
    def get_full_name(self):
        """
        Return the first name plus the last name, with a space in between.
        """
        full_name = f"{self.first_name} {self.last_name}"
        return full_name.strip()
    
    def get_short_name(self):
        """
        Return the short name for the user.
        """
        return self.first_name
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.phone_number})"
    
    def clean(self):
        """
        Custom validation for the user model.
        """
        super().clean()
        
        # Validate role is one of the allowed choices
        valid_roles = [choice[0] for choice in self.ROLE_CHOICES]
        if self.role not in valid_roles:
            raise models.ValidationError({'role': _('Invalid role specified.')})