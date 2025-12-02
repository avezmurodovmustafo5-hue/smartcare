from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import Kindergarten, Group, Child, ParentProfile, ChildParent


@admin.register(Kindergarten)
class KindergartenAdmin(admin.ModelAdmin):
    """
    Admin interface for Kindergarten model.
    """
    list_display = ('name', 'type', 'region', 'city', 'director', 'is_active', 'license_expiry_date')
    list_filter = ('type', 'region', 'city', 'is_active', 'license_expiry_date', 'created_at')
    search_fields = ('name', 'license_number', 'director__first_name', 'director__last_name', 'director__phone_number')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'type', 'is_active')
        }),
        ('License Information', {
            'fields': ('license_number', 'license_expiry_date')
        }),
        ('Address', {
            'fields': ('region', 'city', 'district', 'street', 'house', 'landmark')
        }),
        ('Operational Information', {
            'fields': ('location', 'working_hours', 'meals_count', 'teaching_languages', 'extra_circles', 'comment')
        }),
        ('Management', {
            'fields': ('director',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    """
    Admin interface for Group model.
    """
    list_display = ('name', 'kindergarten', 'educator', 'children_count')
    list_filter = ('kindergarten', 'educator')
    search_fields = ('name', 'kindergarten__name', 'educator__first_name', 'educator__last_name', 'educator__phone_number')
    ordering = ('kindergarten', 'name')
    
    fieldsets = (
        ('Group Information', {
            'fields': ('name', 'kindergarten', 'educator')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def children_count(self, obj):
        """Display number of children in the group."""
        return obj.children.count()
    children_count.short_description = 'Number of Children'


@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    """
    Admin interface for Child model.
    """
    list_display = ('fio', 'gender', 'dob', 'age', 'group', 'get_parents')
    list_filter = ('gender', 'group__kindergarten', 'group', 'group__educator')
    search_fields = ('fio', 'group__name', 'parents__first_name', 'parents__last_name', 'parents__phone_number')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Child Information', {
            'fields': ('fio', 'gender', 'dob', 'group')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_parents(self, obj):
        """Display parents of the child."""
        return ", ".join([f"{parent.first_name} {parent.last_name}" for parent in obj.parents.all()])
    get_parents.short_description = 'Parents'
    
    def age(self, obj):
        """Display calculated age of the child."""
        return obj.get_age()
    age.short_description = 'Age'


@admin.register(ParentProfile)
class ParentProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for ParentProfile model.
    """
    list_display = ('user', 'relation_type', 'created_at')
    list_filter = ('relation_type', 'created_at')
    search_fields = ('user__first_name', 'user__last_name', 'user__phone_number')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Parent Information', {
            'fields': ('user', 'relation_type')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ChildParent)
class ChildParentAdmin(admin.ModelAdmin):
    """
    Admin interface for ChildParent model.
    """
    list_display = ('child', 'parent', 'relation_type', 'created_at')
    list_filter = ('relation_type', 'created_at')
    search_fields = ('child__fio', 'parent__first_name', 'parent__last_name', 'parent__phone_number')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Relationship Information', {
            'fields': ('child', 'parent', 'relation_type')
        }),
    )
    
    readonly_fields = ('created_at',)