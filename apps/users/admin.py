from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from phonenumber_field.widgets import PhoneNumberPrefixWidget
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """
    Custom admin for CustomUser model.
    """
    # Fields to display in the list view
    list_display = ('phone_number', 'first_name', 'last_name', 'role', 'is_active', 'date_joined')
    
    # Fields to use for search
    search_fields = ('phone_number', 'first_name', 'last_name')
    
    # Fields to filter by
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser', 'date_joined', 'last_login')
    
    # Ordering
    ordering = ('-date_joined',)
    
    # Define fieldsets for different sections
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    # Fieldsets for add user form
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )
    
    # Fields to show in detail view
    readonly_fields = ('date_joined', 'last_login')
    
    # Widget customization
    formfield_overrides = {
        # Customize phone number widget if needed
    }
    
    def get_form(self, request, obj=None, **kwargs):
        """
        Customize form based on user permissions.
        """
        form = super().get_form(request, obj, **kwargs)
        
        # Limit role choices for non-superusers
        if not request.user.is_superuser:
            # Only superusers can assign ADMIN role
            if 'role' in form.base_fields:
                role_choices = [
                    choice for choice in CustomUser.ROLE_CHOICES 
                    if choice[0] != 'ADMIN' or request.user.is_superuser
                ]
                form.base_fields['role'].choices = role_choices
        
        return form
    
    def get_queryset(self, request):
        """
        Customize queryset based on user permissions.
        """
        qs = super().get_queryset(request)
        
        # Non-superusers can only see non-admin users
        if not request.user.is_superuser:
            qs = qs.exclude(role='ADMIN')
        
        return qs
    
    def has_add_permission(self, request):
        """
        Only superusers can add users.
        """
        return request.user.is_superuser
    
    def has_change_permission(self, request, obj=None):
        """
        Users can change their own profile, admins can change others.
        """
        if obj is None:
            return True
        if request.user.is_superuser:
            return True
        # Users can edit their own profile
        return obj == request.user
    
    def has_delete_permission(self, request, obj=None):
        """
        Only superusers can delete users.
        """
        return request.user.is_superuser


# Register any additional models if needed
# from .models import ParentProfile
# admin.site.register(ParentProfile)