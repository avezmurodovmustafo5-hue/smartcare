from rest_framework.routers import DefaultRouter
from apps.schedule.api.views import DailyScheduleViewSet, ScheduleTemplateViewSet


router = DefaultRouter()
router.register(r'schedules', DailyScheduleViewSet, basename='schedule')
router.register(r'schedule-templates', ScheduleTemplateViewSet, basename='schedule-template')

urlpatterns = router.urls