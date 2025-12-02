from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Allow access only to admin users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'ADMIN')

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'ADMIN')


class IsDirector(BasePermission):
    """
    Allow access only to director users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'DIRECTOR')

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'DIRECTOR')


class IsEducator(BasePermission):
    """
    Allow access only to educator users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'EDUCATOR')

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'EDUCATOR')


class IsParent(BasePermission):
    """
    Allow access only to parent users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'PARENT')

    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and 
                   request.user.role == 'PARENT')


class IsOwnKindergarten(BasePermission):
    """
    Allow access only to users of their own kindergarten.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if hasattr(obj, 'kindergarten'):
            return obj.kindergarten.director == request.user
        
        if hasattr(obj, 'group') and hasattr(obj.group, 'kindergarten'):
            return obj.group.kindergarten.director == request.user
        
        return False


class IsOwnGroup(BasePermission):
    """
    Allow access only to users of their own groups.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if request.user.role == 'DIRECTOR':
            return obj.kindergarten.director == request.user
        
        if request.user.role == 'EDUCATOR':
            return obj.educator == request.user
        
        return False


class IsOwnChild(BasePermission):
    """
    Allow access only to parents of their own children.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'ADMIN':
            return True
        
        if request.user.role == 'PARENT':
            if hasattr(obj, 'parents'):
                return obj.parents.filter(id=request.user.id).exists()
            elif hasattr(obj, 'parent'):
                return obj.parent == request.user
        
        return False