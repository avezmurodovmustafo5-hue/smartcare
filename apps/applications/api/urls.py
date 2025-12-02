from rest_framework.routers import DefaultRouter
from apps.applications.api.views import OnlineApplicationViewSet


router = DefaultRouter()
router.register(r'applications', OnlineApplicationViewSet, basename='application')

urlpatterns = router.urls