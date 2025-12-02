from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from apps.menu.models import Menu
from apps.menu.api.serializers import (
    MenuSerializer, 
    MenuCreateSerializer
)
from apps.users.permissions import IsAdmin, IsDirector, IsEducator


class MenuViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing menus.
    """
    queryset = Menu.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['kindergarten', 'group', 'menu_type', 'day_of_week', 'date', 'is_template']
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == 'create':
            return MenuCreateSerializer
        return MenuSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update']:
            permission_classes = [IsAdmin, IsDirector]
        elif self.action == 'destroy':
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter queryset based on user role.
        """
        user = self.request.user
        
        if user.role == 'ADMIN':
            return Menu.objects.all()
        elif user.role == 'DIRECTOR':
            # Directors can see menus for their kindergarten
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                return Menu.objects.filter(kindergarten=director_kindergarten)
            else:
                return Menu.objects.none()
        elif user.role == 'EDUCATOR':
            # Educators can see menus for their groups
            return Menu.objects.filter(group__educator=user)
        elif user.role == 'PARENT':
            # Parents can see menus for their children's groups
            return Menu.objects.filter(
                group__children__parents=user
            ).distinct()
        
        return Menu.objects.none()
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def for_today(self, request):
        """
        Get menus for today.
        """
        from datetime import date
        queryset = self.filter_queryset(
            self.get_queryset().filter(date=date.today())
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_group(self, request):
        """
        Get menus grouped by group.
        """
        group_id = request.query_params.get('group_id', None)
        if group_id:
            queryset = self.filter_queryset(
                self.get_queryset().filter(group_id=group_id)
            )
        else:
            queryset = self.filter_queryset(self.get_queryset())
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class MenuTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing menu templates.
    """
    queryset = Menu.objects.filter(is_template=True)
    serializer_class = MenuSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['kindergarten', 'group', 'menu_type', 'day_of_week']
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update']:
            permission_classes = [IsAdmin, IsDirector]
        elif self.action == 'destroy':
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter queryset based on user role.
        """
        user = self.request.user
        
        if user.role == 'ADMIN':
            return Menu.objects.filter(is_template=True)
        elif user.role == 'DIRECTOR':
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                return Menu.objects.filter(
                    kindergarten=director_kindergarten,
                    is_template=True
                )
            else:
                return Menu.objects.none()
        elif user.role == 'EDUCATOR':
            return Menu.objects.filter(
                group__educator=user,
                is_template=True
            )
        
        return Menu.objects.none()