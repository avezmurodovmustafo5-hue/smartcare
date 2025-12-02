from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from apps.attendance.models import Attendance
from apps.attendance.api.serializers import (
    AttendanceSerializer, 
    AttendanceCreateSerializer
)
from apps.users.permissions import IsAdmin, IsDirector, IsEducator, IsParent


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing attendance records.
    """
    queryset = Attendance.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['child', 'date', 'status']
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == 'create':
            return AttendanceCreateSerializer
        return AttendanceSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update']:
            permission_classes = [IsEducator, IsAdmin]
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
            return Attendance.objects.all()
        elif user.role == 'DIRECTOR':
            # Directors can see attendance for their kindergarten
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                return Attendance.objects.filter(
                    child__group__kindergarten=director_kindergarten
                )
            else:
                return Attendance.objects.none()
        elif user.role == 'EDUCATOR':
            # Educators can see attendance for their groups
            return Attendance.objects.filter(
                child__group__educator=user
            )
        elif user.role == 'PARENT':
            # Parents can see attendance for their children
            return Attendance.objects.filter(
                child__parents=user
            )
        
        return Attendance.objects.none()
    
    @action(detail=False, methods=['post'], permission_classes=[IsEducator, IsAdmin])
    def bulk_create(self, request):
        """
        Create multiple attendance records at once.
        """
        serializer = self.get_serializer(data=request.data, many=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_children(self, request):
        """
        Get attendance records for children of the current user (for parents).
        """
        if request.user.role != 'PARENT':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only parents can access this endpoint")
        
        queryset = self.filter_queryset(
            self.get_queryset()
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)