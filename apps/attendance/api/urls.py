from rest_framework.routers import DefaultRouter
from apps.attendance.api.views import AttendanceViewSet


router = DefaultRouter()
router.register(r'attendance', AttendanceViewSet, basename='attendance')

urlpatterns = router.urls