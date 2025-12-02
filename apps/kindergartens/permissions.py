from rest_framework.permissions import BasePermission


class IsAdminOrDirector(BasePermission):
    """
    Allow access to admin and director users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'DIRECTOR'])

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'DIRECTOR'])


class IsAdminOrEducator(BasePermission):
    """
    Allow access to admin and educator users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'EDUCATOR'])

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'EDUCATOR'])


class IsAdminOrParent(BasePermission):
    """
    Allow access to admin and parent users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'PARENT'])

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'PARENT'])