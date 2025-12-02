from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """
    Admin interface for Attendance model.
    """
    list_display = ('child', 'date', 'status', 'reason', 'created_at')
    list_filter = ('status', 'date', 'created_at', 'child__group__kindergarten', 'child__group')
    search_fields = ('child__fio', 'child__group__name', 'child__group__kindergarten__name', 'reason')
    ordering = ('-date', 'child__fio')
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('child', 'date', 'status', 'reason')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        queryset = super().get_queryset(request)
        return queryset.select_related('child', 'child__group', 'child__group__kindergarten')