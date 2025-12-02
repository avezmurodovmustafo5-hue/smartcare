from rest_framework.permissions import BasePermission


class IsAdminOrDirectorCanView(BasePermission):
    """
    Allow view access to admin and director users.
    """
    def has_permission(self, request, view):
        if view.action == 'create':
            # Public endpoint for creating applications
            return True
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'DIRECTOR'])

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'DIRECTOR'])


class IsAdminCanModify(BasePermission):
    """
    Allow modification access only to admin users.
    """
    def has_permission(self, request, view):
        if view.action in ['list', 'retrieve']:
            return bool(request.user and request.user.is_authenticated and 
                       request.user.role in ['ADMIN', 'DIRECTOR'])
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'ADMIN')

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'ADMIN')