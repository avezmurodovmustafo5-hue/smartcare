from rest_framework.routers import DefaultRouter
from apps.kindergartens.api.views import KindergartenViewSet, GroupViewSet, ChildViewSet


router = DefaultRouter()
router.register(r'kindergartens', KindergartenViewSet, basename='kindergarten')
router.register(r'groups', GroupViewSet, basename='group')
router.register(r'children', ChildViewSet, basename='child')

urlpatterns = router.urls