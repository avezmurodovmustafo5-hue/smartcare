from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.contrib.auth import get_user_model
from apps.users.api.serializers import UserSerializer, UserCreateSerializer
from apps.users.permissions import IsAdmin, IsDirector, IsEducator, IsParent


User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users.
    """
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['create', 'list', 'retrieve']:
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
            return User.objects.all()
        elif user.role == 'DIRECTOR':
            # Directors can see users in their kindergarten
            from apps.kindergartens.models import Kindergarten
            director_kindergarten = Kindergarten.objects.filter(director=user).first()
            if director_kindergarten:
                # Get users related to the director's kindergarten
                from apps.kindergartens.models import Group, Child, ChildParent
                educator_ids = Group.objects.filter(
                    kindergarten=director_kindergarten
                ).values_list('educator_id', flat=True)
                
                child_ids = Group.objects.filter(
                    kindergarten=director_kindergarten
                ).values_list('children__id', flat=True)
                
                parent_ids = ChildParent.objects.filter(
                    child_id__in=child_ids
                ).values_list('parent_id', flat=True)
                
                all_ids = set(list(educator_ids) + list(parent_ids) + [user.id])
                return User.objects.filter(id__in=all_ids)
            else:
                return User.objects.filter(id=user.id)
        elif user.role == 'EDUCATOR':
            # Educators can see their children's parents
            from apps.kindergartens.models import Group, Child, ChildParent
            educator_groups = Group.objects.filter(educator=user)
            child_ids = Child.objects.filter(
                group__in=educator_groups
            ).values_list('id', flat=True)
            
            parent_ids = ChildParent.objects.filter(
                child_id__in=child_ids
            ).values_list('parent_id', flat=True)
            
            all_ids = set(list(parent_ids) + [user.id])
            return User.objects.filter(id__in=all_ids)
        elif user.role == 'PARENT':
            # Parents can only see themselves
            return User.objects.filter(id=user.id)
        
        return User.objects.none()
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """
        Get current user's profile.
        """
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put'], permission_classes=[IsAuthenticated])
    def update_profile(self, request):
        """
        Update current user's profile.
        """
        user = request.user
        serializer = self.get_serializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)