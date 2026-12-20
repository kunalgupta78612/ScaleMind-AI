"""Object-level permissions for user-owned applications."""

from rest_framework.permissions import BasePermission


class IsApplicationOwnerOrAdmin(BasePermission):
    """Allow access to application owners or ADMIN/superuser accounts."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser or getattr(user, "role", None) == "ADMIN":
            return True
        return obj.owner_id == user.id
