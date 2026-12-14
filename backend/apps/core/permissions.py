"""Role-based DRF permission classes."""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdmin(BasePermission):
    """Allow access only to users with the ADMIN role or superusers."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_superuser or getattr(user, "role", None) == "ADMIN")
        )


class IsAdminOrOperator(BasePermission):
    """Allow access only to ADMIN or OPERATOR users."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_superuser or getattr(user, "role", None) in ("ADMIN", "OPERATOR"))
        )


class IsAdminOrOperatorOrReadOnly(BasePermission):
    """Allow read-only access to any authenticated user (including VIEWER).

    Write operations (POST, PUT, PATCH, DELETE) require ADMIN or OPERATOR role.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return bool(user.is_superuser or getattr(user, "role", None) in ("ADMIN", "OPERATOR"))
