"""ViewSet for external application registration, management, and key regeneration."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.infrastructure.models import ManagedApplication

from .permissions import IsApplicationOwnerOrAdmin
from .serializers import ApplicationCreateSerializer, ApplicationSerializer
from .services import assign_new_api_key


class ApplicationViewSet(viewsets.ModelViewSet):
    """Authenticated CRUD API for registered applications and API keys."""

    permission_classes = (IsApplicationOwnerOrAdmin,)

    def get_queryset(self):
        user = self.request.user
        queryset = ManagedApplication.objects.select_related("owner")
        if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
            queryset = queryset.filter(owner=user)

        status_param = self.request.query_params.get("status")
        if status_param:
            upper_status = status_param.upper()
            if upper_status == "ACTIVE":
                queryset = queryset.filter(is_active=True)
            elif upper_status == "INACTIVE":
                queryset = queryset.filter(is_active=False)

        app_type = self.request.query_params.get("app_type")
        if app_type:
            queryset = queryset.filter(app_type=app_type.upper())

        return queryset

    def get_serializer_class(self):
        if self.action == "create":
            return ApplicationCreateSerializer
        return ApplicationSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"], url_path="regenerate-key")
    def regenerate_key(self, request, pk=None):
        """Generate a new API key, invalidating the old one and returning it once."""
        application = self.get_object()
        raw_key = assign_new_api_key(application, save=True)
        return Response(
            {
                "id": application.id,
                "app_id": str(application.app_id),
                "api_key": raw_key,
                "api_key_prefix": application.api_key_prefix,
                "api_key_created_at": application.api_key_created_at,
                "warning": "Store this API key securely. It will not be shown again.",
            },
            status=status.HTTP_200_OK,
        )
