from django.contrib import admin
from .models import OnlineApplication


@admin.register(OnlineApplication)
class OnlineApplicationAdmin(admin.ModelAdmin):
    """
    Admin interface for OnlineApplication model.
    """
    list_display = ('child_fio', 'applicant_fio', 'kindergarten', 'child_gender', 'child_dob', 'contact_phone', 'application_date', 'is_read')
    list_filter = ('is_read', 'applicant_relation_type', 'child_gender', 'kindergarten', 'application_date')
    search_fields = ('applicant_fio', 'child_fio', 'contact_phone', 'kindergarten__name')
    ordering = ('-application_date',)
    date_hierarchy = 'application_date'
    
    fieldsets = (
        ('Applicant Information', {
            'fields': ('applicant_fio', 'applicant_relation_type', 'contact_phone')
        }),
        ('Child Information', {
            'fields': ('child_fio', 'child_gender', 'child_dob')
        }),
        ('Application Details', {
            'fields': ('kindergarten', 'application_date', 'is_read')
        }),
    )
    
    readonly_fields = ('application_date',)
    
    def mark_as_read(self, request, queryset):
        """Custom action to mark applications as read."""
        queryset.update(is_read=True)
    
    def mark_as_unread(self, request, queryset):
        """Custom action to mark applications as unread."""
        queryset.update(is_read=False)
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    # Mark as read by default when viewing individual application
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """Mark application as read when viewed individually."""
        if object_id:
            obj = self.get_object(request, object_id)
            if obj and not obj.is_read:
                obj.is_read = True
                obj.save()
        return super().change_view(request, object_id, form_url, extra_context)