"""API views for CPU & RAM metric ingestion and retrieval."""

from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.infrastructure.models import ManagedApplication

from .authentication import ApplicationApiKeyAuthentication
from .collector import collect_host_metrics, collect_process_metrics
from .models import ApplicationMetric
from .serializers import (
    ApplicationMetricSerializer,
    CollectSampleSerializer,
    MetricIngestSerializer,
)


class HasAuthenticatedApplication(permissions.BasePermission):
    """Allows access only when ApplicationApiKeyAuthentication verified an active app."""

    def has_permission(self, request, view):
        return bool(getattr(request, "authenticated_application", None))


def _filter_apps_for_user(user):
    queryset = ManagedApplication.objects.all()
    if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
        queryset = queryset.filter(owner=user)
    return queryset


def _filter_metrics_for_request(request):
    user = request.user
    queryset = ApplicationMetric.objects.select_related("application")
    if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
        queryset = queryset.filter(application__owner=user)

    app_id = request.query_params.get("application")
    if app_id:
        queryset = queryset.filter(application_id=app_id)

    scope = request.query_params.get("scope")
    if scope:
        queryset = queryset.filter(metric_scope=scope.upper())

    start_raw = request.query_params.get("start")
    if start_raw:
        start_dt = parse_datetime(start_raw)
        if start_dt:
            queryset = queryset.filter(timestamp__gte=start_dt)

    end_raw = request.query_params.get("end")
    if end_raw:
        end_dt = parse_datetime(end_raw)
        if end_dt:
            queryset = queryset.filter(timestamp__lte=end_dt)

    return queryset


class MetricListCreateView(generics.ListCreateAPIView):
    """POST: Ingest CPU/RAM metrics using X-Application-ID + X-API-Key.
    GET: List historical metrics for user-owned applications (JWT).
    """

    def get_authenticators(self):
        if self.request and self.request.method == "POST":
            return [ApplicationApiKeyAuthentication()]
        return [JWTAuthentication()]

    def get_permissions(self):
        if self.request and self.request.method == "POST":
            return [HasAuthenticatedApplication()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.request and self.request.method == "POST":
            return MetricIngestSerializer
        return ApplicationMetricSerializer

    def get_queryset(self):
        return _filter_metrics_for_request(self.request)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        metric = serializer.save(application=request.authenticated_application)
        output = ApplicationMetricSerializer(metric).data
        return Response(output, status=status.HTTP_201_CREATED)


class LatestMetricView(APIView):
    """Retrieve the latest metric snapshot for a specific application."""

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        app_id = request.query_params.get("application")
        scope = request.query_params.get("scope")

        if app_id:
            app = get_object_or_404(_filter_apps_for_user(request.user), pk=app_id)
            qs = ApplicationMetric.objects.filter(application=app)
            if scope:
                qs = qs.filter(metric_scope=scope.upper())
            latest = qs.first()
            if not latest:
                return Response({"application": app.id, "latest": None}, status=status.HTTP_200_OK)
            return Response(
                {"application": app.id, "latest": ApplicationMetricSerializer(latest).data},
                status=status.HTTP_200_OK,
            )

        # Return latest per owned application
        apps = _filter_apps_for_user(request.user)
        results = []
        for app in apps:
            qs = ApplicationMetric.objects.filter(application=app)
            if scope:
                qs = qs.filter(metric_scope=scope.upper())
            latest = qs.first()
            if latest:
                results.append(ApplicationMetricSerializer(latest).data)
        return Response({"results": results}, status=status.HTTP_200_OK)


class MetricHistoryView(APIView):
    """Retrieve chronological CPU & RAM history formatted for Chart.js."""

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        app_id = request.query_params.get("application")
        if not app_id:
            return Response(
                {"detail": "Query parameter 'application' is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        app = get_object_or_404(_filter_apps_for_user(request.user), pk=app_id)
        try:
            limit = min(max(int(request.query_params.get("limit", 30)), 1), 500)
        except ValueError:
            limit = 30

        qs = ApplicationMetric.objects.filter(application=app)
        scope = request.query_params.get("scope")
        if scope:
            qs = qs.filter(metric_scope=scope.upper())

        points = list(qs[:limit])
        points.reverse()  # Chronological order for charts

        serialized = ApplicationMetricSerializer(points, many=True).data
        return Response(
            {
                "application": app.id,
                "application_name": app.name,
                "count": len(serialized),
                "results": serialized,
            },
            status=status.HTTP_200_OK,
        )


class CollectSampleView(APIView):
    """Collect a local psutil CPU/RAM sample for a user-owned active application."""

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        serializer = CollectSampleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        app = get_object_or_404(
            _filter_apps_for_user(request.user),
            pk=serializer.validated_data["application"],
        )
        if not app.is_active:
            raise PermissionDenied("Cannot collect metrics for an inactive application.")

        scope = serializer.validated_data["scope"]
        sample = (
            collect_host_metrics()
            if scope == ApplicationMetric.MetricScope.HOST
            else collect_process_metrics()
        )
        metric = ApplicationMetric.objects.create(
            application=app,
            metric_scope=sample["metric_scope"],
            cpu_percent=sample["cpu_percent"],
            ram_used_mb=sample["ram_used_mb"],
            ram_percent=sample["ram_percent"],
            ram_available_mb=sample["ram_available_mb"],
            ram_total_mb=sample["ram_total_mb"],
        )
        return Response(ApplicationMetricSerializer(metric).data, status=status.HTTP_201_CREATED)
