from django.contrib import admin
from .models import DailySchedule, ScheduleDetail


class ScheduleDetailInline(admin.TabularInline):
    """
    Inline admin for ScheduleDetail model.
    """
    model = ScheduleDetail
    extra = 3
    ordering = ('start_time',)


@admin.register(DailySchedule)
class DailyScheduleAdmin(admin.ModelAdmin):
    """
    Admin interface for DailySchedule model.
    """
    list_display = ('kindergarten', 'group', 'schedule_type', 'day_of_week', 'date', 'is_template', 'created_at')
    list_filter = ('schedule_type', 'is_template', 'day_of_week', 'date', 'created_at', 'kindergarten', 'group')
    search_fields = ('kindergarten__name', 'group__name')
    ordering = ('-created_at', 'kindergarten', 'group')
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Schedule Information', {
            'fields': ('kindergarten', 'group', 'schedule_type', 'is_template')
        }),
        ('Schedule Timing', {
            'fields': ('day_of_week', 'date')
        }),
    )
    
    inlines = [ScheduleDetailInline]
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        queryset = super().get_queryset(request)
        return queryset.select_related('kindergarten', 'group')


@admin.register(ScheduleDetail)
class ScheduleDetailAdmin(admin.ModelAdmin):
    """
    Admin interface for ScheduleDetail model.
    """
    list_display = ('schedule', 'start_time', 'end_time', 'activity_name')
    list_filter = ('schedule__kindergarten', 'schedule__group', 'start_time', 'end_time')
    search_fields = ('activity_name', 'schedule__kindergarten__name', 'schedule__group__name')
    ordering = ('schedule', 'start_time')
    
    fieldsets = (
        ('Schedule Detail Information', {
            'fields': ('schedule', 'start_time', 'end_time', 'activity_name')
        }),
    )