"""Serializers for metric ingestion and retrieval."""

from django.utils import timezone
from rest_framework import serializers

from .models import ApplicationMetric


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
