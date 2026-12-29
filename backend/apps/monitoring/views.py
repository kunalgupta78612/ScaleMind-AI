"""API views for CPU & RAM metric ingestion and retrieval."""

from django.db.models import Max, Min, Sum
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
from .models import ApiTrafficMetric, ApplicationMetric
from .serializers import (
    ApiTrafficMetricSerializer,
    ApplicationMetricSerializer,
    CollectSampleSerializer,
    MetricIngestSerializer,
    TrafficMetricIngestSerializer,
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


    class TrafficMetricListCreateView(generics.ListCreateAPIView):
        """POST: Ingest single or batched API traffic & response-time metrics via API key.
        GET: List API traffic metrics for user-owned applications via JWT.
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
                return TrafficMetricIngestSerializer
            return ApiTrafficMetricSerializer

        def get_queryset(self):
            user = self.request.user
            queryset = ApiTrafficMetric.objects.select_related("application")
            if not (user.is_superuser or getattr(user, "role", None) == "ADMIN"):
                queryset = queryset.filter(application__owner=user)

            app_id = self.request.query_params.get("application")
            if app_id:
                queryset = queryset.filter(application_id=app_id)

            endpoint = self.request.query_params.get("endpoint")
            if endpoint:
                queryset = queryset.filter(endpoint=endpoint)

            method = self.request.query_params.get("method")
            if method:
                queryset = queryset.filter(http_method=method.upper())

            start_raw = self.request.query_params.get("start")
            if start_raw:
                start_dt = parse_datetime(start_raw)
                if start_dt:
                    queryset = queryset.filter(timestamp__gte=start_dt)

            end_raw = self.request.query_params.get("end")
            if end_raw:
                end_dt = parse_datetime(end_raw)
                if end_dt:
                    queryset = queryset.filter(timestamp__lte=end_dt)

            return queryset

        def create(self, request, *args, **kwargs):
            raw_data = request.data
            is_batch = isinstance(raw_data, list) or (
                isinstance(raw_data, dict) and isinstance(raw_data.get("metrics"), list)
            )
            items = raw_data.get("metrics") if isinstance(raw_data, dict) and "metrics" in raw_data else raw_data

            if is_batch:
                if not items:
                    return Response(
                        {"detail": "At least one traffic metric item is required."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                serializer = self.get_serializer(data=items, many=True)
                serializer.is_valid(raise_exception=True)
                records = serializer.save(application=request.authenticated_application)
                output = ApiTrafficMetricSerializer(records, many=True).data
                return Response({"count": len(output), "results": output}, status=status.HTTP_201_CREATED)

            serializer = self.get_serializer(data=raw_data)
            serializer.is_valid(raise_exception=True)
            record = serializer.save(application=request.authenticated_application)
            return Response(ApiTrafficMetricSerializer(record).data, status=status.HTTP_201_CREATED)


    class TrafficSummaryView(APIView):
        """Aggregated API traffic totals, endpoint/method breakdown, and chart series."""

        permission_classes = (permissions.IsAuthenticated,)

        def get(self, request):
            app_id = request.query_params.get("application")
            if not app_id:
                return Response(
                    {"detail": "Query parameter 'application' is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            app = get_object_or_404(_filter_apps_for_user(request.user), pk=app_id)
            qs = ApiTrafficMetric.objects.filter(application=app)

            endpoint = request.query_params.get("endpoint")
            if endpoint:
                qs = qs.filter(endpoint=endpoint)

            method = request.query_params.get("method")
            if method:
                qs = qs.filter(http_method=method.upper())

            try:
                limit = min(max(int(request.query_params.get("limit", 30)), 1), 200)
            except ValueError:
                limit = 30

            agg = qs.aggregate(
                total_requests=Sum("total_requests"),
                success_2xx=Sum("success_2xx"),
                error_4xx=Sum("error_4xx"),
                error_5xx=Sum("error_5xx"),
                min_response_time_ms=Min("min_response_time_ms"),
                max_response_time_ms=Max("max_response_time_ms"),
                last_updated=Max("timestamp"),
            )

            total_reqs = agg["total_requests"] or 0
            success_2xx = agg["success_2xx"] or 0
            error_4xx = agg["error_4xx"] or 0
            error_5xx = agg["error_5xx"] or 0

            # Weighted average response time across all matching rows
            weighted_sum = 0.0
            for row in qs.values("total_requests", "avg_response_time_ms"):
                weighted_sum += row["total_requests"] * row["avg_response_time_ms"]
            avg_rt = round(weighted_sum / total_reqs, 2) if total_reqs > 0 else 0.0

            # Endpoint + HTTP method breakdown
            endpoint_rows = list(
                qs.values("endpoint", "http_method")
                .annotate(
                    total_requests=Sum("total_requests"),
                    success_2xx=Sum("success_2xx"),
                    error_4xx=Sum("error_4xx"),
                    error_5xx=Sum("error_5xx"),
                    min_response_time_ms=Min("min_response_time_ms"),
                    max_response_time_ms=Max("max_response_time_ms"),
                )
                .order_by("-total_requests")
            )

            for ep in endpoint_rows:
                ep_qs = qs.filter(endpoint=ep["endpoint"], http_method=ep["http_method"])
                ep_weighted = sum(
                    r["total_requests"] * r["avg_response_time_ms"]
                    for r in ep_qs.values("total_requests", "avg_response_time_ms")
                )
                ep["avg_response_time_ms"] = (
                    round(ep_weighted / ep["total_requests"], 2) if ep["total_requests"] else 0.0
                )

            recent_points = list(qs[:limit])
            recent_points.reverse()
            series = ApiTrafficMetricSerializer(recent_points, many=True).data

            return Response(
                {
                    "application": app.id,
                    "application_name": app.name,
                    "totals": {
                        "total_requests": total_reqs,
                        "success_2xx": success_2xx,
                        "error_4xx": error_4xx,
                        "error_5xx": error_5xx,
                        "failed_requests": error_4xx + error_5xx,
                        "avg_response_time_ms": avg_rt,
                        "min_response_time_ms": agg["min_response_time_ms"] or 0.0,
                        "max_response_time_ms": agg["max_response_time_ms"] or 0.0,
                        "last_updated": agg["last_updated"],
                    },
                    "endpoints": endpoint_rows,
                    "series": series,
                },
                status=status.HTTP_200_OK,
            )
