from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from apps.applications.models import OnlineApplication
from apps.applications.api.serializers import (
    OnlineApplicationSerializer, 
    OnlineApplicationCreateSerializer
)
from apps.users.permissions import IsAdmin, IsDirector


class OnlineApplicationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing online applications.
    """
    queryset = OnlineApplication.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['kindergarten', 'is_read', 'applicant_relation_type', 'child_gender']
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == 'create':
            return OnlineApplicationCreateSerializer
        return OnlineApplicationSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'create':
            # Public endpoint for creating applications
            permission_classes = [AllowAny]
        elif self.action in ['list', 'retrieve']:
            permission_classes = [IsAdmin, IsDirector]
        elif self.action in ['update', 'partial_update', 'destroy']:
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
            return OnlineApplication.objects.all()
        elif user.role == 'DIRECTOR':
            # Directors can see applications for their kindergarten
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                return OnlineApplication.objects.filter(kindergarten=director_kindergarten)
            else:
                return OnlineApplication.objects.none()
        else:
            # Other roles cannot see applications
            return OnlineApplication.objects.none()
    
    @action(detail=True, methods=['patch'], permission_classes=[IsAdmin, IsDirector])
    def mark_as_read(self, request, pk=None):
        """
        Mark an application as read.
        """
        application = self.get_object()
        application.is_read = True
        application.save()
        serializer = self.get_serializer(application)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin, IsDirector])
    def unread(self, request):
        """
        Get all unread applications.
        """
        queryset = self.filter_queryset(
            self.get_queryset().filter(is_read=False)
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)