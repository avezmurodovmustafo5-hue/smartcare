from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum
from django.utils import timezone
from apps.kindergartens.models import Kindergarten, Group, Child
from apps.kindergartens.api.serializers import (
    KindergartenSerializer, GroupSerializer,
    ChildSerializer, ChildParentSerializer
)
from apps.users.permissions import IsAdmin, IsDirector, IsEducator, IsParent


class KindergartenViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing kindergartens.
    """
    queryset = Kindergarten.objects.all()
    serializer_class = KindergartenSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['type', 'region', 'city', 'is_active']
    search_fields = ['name', 'region', 'city']
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create']:
            permission_classes = [IsAdmin]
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
            return Kindergarten.objects.all()
        elif user.role == 'DIRECTOR':
            return Kindergarten.objects.filter(director=user)
        elif user.role == 'EDUCATOR':
            # Educators can see kindergartens where they are assigned to groups
            return Kindergarten.objects.filter(groups__educator=user).distinct()
        elif user.role == 'PARENT':
            # Parents can see kindergartens where their children are enrolled
            return Kindergarten.objects.filter(
                groups__children__parents=user
            ).distinct()
        
        return Kindergarten.objects.none()
    
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def statistics(self, request, pk=None):
        """
        Get detailed statistics for a kindergarten.
        """
        kindergarten = self.get_object()
        
        stats = {
            'basic': {
                'total_groups': kindergarten.groups.count(),
                'total_children': kindergarten.groups.aggregate(
                    total_children=Sum('children')
                )['total_children'] or 0,
                'total_educators': kindergarten.groups.values('educator').exclude(educator=None).count(),
                'license_valid': kindergarten.is_license_valid(),
                'days_until_license_expiry': (
                    (kindergarten.license_expiry_date - timezone.now().date()).days
                    if kindergarten.license_expiry_date
                    else None
                )
            },
            'by_group': self._get_group_statistics(kindergarten),
            'recent_activity': self._get_recent_activity(kindergarten)
        }
        
        return Response(stats)
    
    def _get_group_statistics(self, kindergarten):
        """Get statistics by group."""
        from django.db.models import Count
        
        groups = kindergarten.groups.all().annotate(
            children_count=Count('children')
        )
        
        stats = {}
        for group in groups:
            stats[group.name] = {
                'children_count': group.children_count,
                'educator': group.educator.get_full_name() if group.educator else None
            }
        
        return stats
    
    def _get_recent_activity(self, kindergarten):
        """Get recent activity for kindergarten."""
        # This would typically involve audit logs or activity tracking
        # For now, we'll return a placeholder
        from datetime import timedelta
        from django.utils import timezone
        
        recent_date = timezone.now() - timedelta(days=7)
        
        # Placeholder implementation - would need actual activity tracking
        return {
            'last_updated': kindergarten.updated_at,
            'recent_changes': 0  # Placeholder
        }


class GroupViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing groups.
    """
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create']:
            permission_classes = [IsAdmin, IsDirector]
        elif self.action in ['update', 'partial_update', 'destroy']:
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
            return Group.objects.all()
        elif user.role == 'DIRECTOR':
            return Group.objects.filter(kindergarten__director=user)
        elif user.role == 'EDUCATOR':
            return Group.objects.filter(educator=user)
        elif user.role == 'PARENT':
            return Group.objects.filter(children__parents=user).distinct()
        
        return Group.objects.none()


class ChildViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing children.
    """
    queryset = Child.objects.all()
    serializer_class = ChildSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create']:
            permission_classes = [IsAdmin]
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
            return Child.objects.all()
        elif user.role == 'DIRECTOR':
            return Child.objects.filter(group__kindergarten__director=user)
        elif user.role == 'EDUCATOR':
            return Child.objects.filter(group__educator=user)
        elif user.role == 'PARENT':
            return Child.objects.filter(parents=user)
        
        return Child.objects.none()