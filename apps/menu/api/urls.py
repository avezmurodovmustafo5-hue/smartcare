from rest_framework.routers import DefaultRouter
from apps.menu.api.views import MenuViewSet, MenuTemplateViewSet


router = DefaultRouter()
router.register(r'menus', MenuViewSet, basename='menu')
router.register(r'menu-templates', MenuTemplateViewSet, basename='menu-template')

urlpatterns = router.urls