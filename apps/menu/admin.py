from django.contrib import admin
from .models import Menu, MenuDetail


class MenuDetailInline(admin.TabularInline):
    """
    Inline admin for MenuDetail model.
    """
    model = MenuDetail
    extra = 3
    ordering = ('id',)


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    """
    Admin interface for Menu model.
    """
    list_display = ('kindergarten', 'group', 'menu_type', 'day_of_week', 'date', 'is_template', 'created_at')
    list_filter = ('menu_type', 'is_template', 'day_of_week', 'date', 'created_at', 'kindergarten', 'group')
    search_fields = ('kindergarten__name', 'group__name')
    ordering = ('-created_at', 'kindergarten', 'group')
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Menu Information', {
            'fields': ('kindergarten', 'group', 'menu_type', 'is_template')
        }),
        ('Menu Timing', {
            'fields': ('day_of_week', 'date')
        }),
    )
    
    inlines = [MenuDetailInline]
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        queryset = super().get_queryset(request)
        return queryset.select_related('kindergarten', 'group')


@admin.register(MenuDetail)
class MenuDetailAdmin(admin.ModelAdmin):
    """
    Admin interface for MenuDetail model.
    """
    list_display = ('menu', 'meal_type', 'dish_names')
    list_filter = ('meal_type', 'menu__kindergarten', 'menu__group')
    search_fields = ('dish_names', 'menu__kindergarten__name', 'menu__group__name')
    ordering = ('menu', 'id')
    
    fieldsets = (
        ('Menu Detail Information', {
            'fields': ('menu', 'meal_type', 'dish_names')
        }),
    )