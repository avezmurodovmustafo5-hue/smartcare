from rest_framework.permissions import BasePermission


class IsAdminOrDirectorCanModify(BasePermission):
    """
    Allow modification access to admin and director users.
    """
    def has_permission(self, request, view):
        if view.action in ['list', 'retrieve']:
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'DIRECTOR'])

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        elif request.user.role == 'DIRECTOR':
            # Directors can modify schedules for their kindergarten
            return obj.kindergarten.director == request.user
        return False


class IsAdminOrEducatorCanView(BasePermission):
    """
    Allow view access to admin, director, and educator users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'DIRECTOR', 'EDUCATOR'])

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        elif request.user.role == 'DIRECTOR':
            return obj.kindergarten.director == request.user
        elif request.user.role == 'EDUCATOR':
            return obj.group.educator == request.user
        return False