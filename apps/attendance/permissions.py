from rest_framework.permissions import BasePermission


class IsAdminOrEducatorCanModify(BasePermission):
    """
    Allow modification access to admin and educator users.
    """
    def has_permission(self, request, view):
        if view.action in ['list', 'retrieve']:
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role in ['ADMIN', 'EDUCATOR'])

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        elif request.user.role == 'EDUCATOR':
            # Educators can modify attendance for their groups
            return obj.child.group.educator == request.user
        return False


class IsAdminCanDelete(BasePermission):
    """
    Allow delete access only to admin users.
    """
    def has_permission(self, request, view):
        if view.action == 'destroy':
            return bool(request.user and request.user.is_authenticated and 
                       request.user.role == 'ADMIN')
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'ADMIN')