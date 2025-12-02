from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from apps.schedule.models import DailySchedule
from apps.schedule.api.serializers import (
    DailyScheduleSerializer, 
    DailyScheduleCreateSerializer
)
from apps.users.permissions import IsAdmin, IsDirector, IsEducator


class DailyScheduleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing daily schedules.
    """
    queryset = DailySchedule.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['kindergarten', 'group', 'schedule_type', 'day_of_week', 'date', 'is_template']
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == 'create':
            return DailyScheduleCreateSerializer
        return DailyScheduleSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update']:
            permission_classes = [IsAdmin, IsDirector, IsEducator]
        elif self.action == 'destroy':
            permission_classes = [IsAdmin, IsDirector]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter queryset based on user role.
        """
        user = self.request.user
        
        if user.role == 'ADMIN':
            return DailySchedule.objects.all()
        elif user.role == 'DIRECTOR':
            # Directors can see schedules for their kindergarten
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                return DailySchedule.objects.filter(kindergarten=director_kindergarten)
            else:
                return DailySchedule.objects.none()
        elif user.role == 'EDUCATOR':
            # Educators can see schedules for their groups
            return DailySchedule.objects.filter(group__educator=user)
        elif user.role == 'PARENT':
            # Parents can see schedules for their children's groups
            return DailySchedule.objects.filter(
                group__children__parents=user
            ).distinct()
        
        return DailySchedule.objects.none()
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def for_today(self, request):
        """
        Get schedules for today.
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
        Get schedules grouped by group.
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


class ScheduleTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing schedule templates.
    """
    queryset = DailySchedule.objects.filter(is_template=True)
    serializer_class = DailyScheduleSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['kindergarten', 'group', 'schedule_type', 'day_of_week']
    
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
            return DailySchedule.objects.filter(is_template=True)
        elif user.role == 'DIRECTOR':
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                return DailySchedule.objects.filter(
                    kindergarten=director_kindergarten,
                    is_template=True
                )
            else:
                return DailySchedule.objects.none()
        elif user.role == 'EDUCATOR':
            return DailySchedule.objects.filter(
                group__educator=user,
                is_template=True
            )
        
        return DailySchedule.objects.none()