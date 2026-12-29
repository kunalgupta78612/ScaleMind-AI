"""API key authentication for external SDK and REST metric ingestion."""

import uuid

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from apps.applications.services import verify_api_key
from apps.infrastructure.models import ManagedApplication


class ApplicationApiKeyAuthentication(BaseAuthentication):
    """Authenticate requests using X-Application-ID and X-API-Key headers."""

    HEADER_APP_ID = "HTTP_X_APPLICATION_ID"
    HEADER_API_KEY = "HTTP_X_API_KEY"

    def authenticate(self, request):
        raw_app_id = request.META.get(self.HEADER_APP_ID)
        raw_api_key = request.META.get(self.HEADER_API_KEY)

        if not raw_app_id and not raw_api_key:
            return None

        if not raw_app_id or not raw_api_key:
            raise AuthenticationFailed("Both X-Application-ID and X-API-Key headers are required.")

        try:
            app_uuid = uuid.UUID(str(raw_app_id).strip())
        except ValueError as exc:
            raise AuthenticationFailed("Invalid X-Application-ID format.") from exc

        try:
            application = ManagedApplication.objects.select_related("owner").get(app_id=app_uuid)
        except ManagedApplication.DoesNotExist as exc:
            raise AuthenticationFailed("Invalid application credentials.") from exc

        if not application.is_active:
            raise AuthenticationFailed("Application is inactive.")

        if not verify_api_key(application, raw_api_key.strip()):
            raise AuthenticationFailed("Invalid application credentials.")

        request.authenticated_application = application
        return (application.owner, application)

    def authenticate_header(self, request):
        return "X-API-Key"
