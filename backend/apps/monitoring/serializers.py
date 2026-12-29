"""Serializers for metric ingestion and retrieval."""

from django.utils import timezone
from rest_framework import serializers

from .models import ApiTrafficMetric, ApplicationMetric


class MetricIngestSerializer(serializers.ModelSerializer):
    """Validates incoming CPU & RAM metrics from SDK or REST clients."""

    timestamp = serializers.DateTimeField(required=False)

    class Meta:
        model = ApplicationMetric
        fields = (
            "metric_scope",
            "cpu_percent",
            "ram_used_mb",
            "ram_percent",
            "ram_available_mb",
            "ram_total_mb",
            "timestamp",
        )

    def validate(self, attrs):
        ram_used = attrs.get("ram_used_mb")
        ram_total = attrs.get("ram_total_mb")
        if ram_total is not None and ram_used is not None and ram_used > ram_total:
            raise serializers.ValidationError(
                {"ram_used_mb": "Used RAM cannot exceed total RAM."}
            )
        if "timestamp" not in attrs or attrs["timestamp"] is None:
            attrs["timestamp"] = timezone.now()
        return attrs


class ApplicationMetricSerializer(serializers.ModelSerializer):
    """Read serializer for stored CPU & RAM metrics."""

    application_name = serializers.CharField(source="application.name", read_only=True)
    application_app_id = serializers.UUIDField(source="application.app_id", read_only=True)

    class Meta:
        model = ApplicationMetric
        fields = (
            "id",
            "application",
            "application_name",
            "application_app_id",
            "metric_scope",
            "cpu_percent",
            "ram_used_mb",
            "ram_percent",
            "ram_available_mb",
            "ram_total_mb",
            "timestamp",
        )
        read_only_fields = fields


class CollectSampleSerializer(serializers.Serializer):
    """Validates local psutil sample collection requests from authenticated dashboard users."""

    application = serializers.IntegerField(min_value=1)
    scope = serializers.ChoiceField(
        choices=ApplicationMetric.MetricScope.choices,
        default=ApplicationMetric.MetricScope.HOST,
    )


ALLOWED_HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "ALL"}


class TrafficMetricIngestSerializer(serializers.ModelSerializer):
    """Validates incoming API traffic and response-time metrics."""

    timestamp = serializers.DateTimeField(required=False)

    class Meta:
        model = ApiTrafficMetric
        fields = (
            "http_method",
            "endpoint",
            "total_requests",
            "success_2xx",
            "error_4xx",
            "error_5xx",
            "avg_response_time_ms",
            "min_response_time_ms",
            "max_response_time_ms",
            "timestamp",
        )

    def validate_http_method(self, value: str) -> str:
        method = str(value or "").strip().upper()
        if method not in ALLOWED_HTTP_METHODS:
            raise serializers.ValidationError(
                f"Unsupported HTTP method '{value}'. Must be one of {sorted(ALLOWED_HTTP_METHODS)}."
            )
        return method

    def validate_endpoint(self, value: str) -> str:
        endpoint = str(value or "").strip()
        if not endpoint:
            raise serializers.ValidationError("Endpoint path cannot be empty.")
        return endpoint[:255]

    def validate(self, attrs):
        total = attrs["total_requests"]
        classified = attrs.get("success_2xx", 0) + attrs.get("error_4xx", 0) + attrs.get("error_5xx", 0)
        if classified > total:
            raise serializers.ValidationError(
                {"total_requests": "Sum of 2xx, 4xx, and 5xx counts cannot exceed total_requests."}
            )

        min_rt = attrs["min_response_time_ms"]
        avg_rt = attrs["avg_response_time_ms"]
        max_rt = attrs["max_response_time_ms"]
        if min_rt > avg_rt or avg_rt > max_rt:
            raise serializers.ValidationError(
                {"avg_response_time_ms": "Response times must satisfy min <= avg <= max."}
            )

        if "timestamp" not in attrs or attrs["timestamp"] is None:
            attrs["timestamp"] = timezone.now()
        return attrs


class ApiTrafficMetricSerializer(serializers.ModelSerializer):
    """Read serializer for stored API traffic and response-time metrics."""

    application_name = serializers.CharField(source="application.name", read_only=True)
    application_app_id = serializers.UUIDField(source="application.app_id", read_only=True)

    class Meta:
        model = ApiTrafficMetric
        fields = (
            "id",
            "application",
            "application_name",
            "application_app_id",
            "http_method",
            "endpoint",
            "total_requests",
            "success_2xx",
            "error_4xx",
            "error_5xx",
            "avg_response_time_ms",
            "min_response_time_ms",
            "max_response_time_ms",
            "timestamp",
        )
        read_only_fields = fields
