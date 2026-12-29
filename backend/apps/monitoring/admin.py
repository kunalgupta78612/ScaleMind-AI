from django.contrib import admin

from .models import ApiTrafficMetric, ApplicationMetric


@admin.register(ApplicationMetric)
class ApplicationMetricAdmin(admin.ModelAdmin):
    list_display = ("application", "metric_scope", "cpu_percent", "ram_percent", "ram_used_mb", "timestamp")
    list_filter = ("metric_scope", "application")
    ordering = ("-timestamp",)


@admin.register(ApiTrafficMetric)
class ApiTrafficMetricAdmin(admin.ModelAdmin):
    list_display = (
        "application",
        "http_method",
        "endpoint",
        "total_requests",
        "success_2xx",
        "error_4xx",
        "error_5xx",
        "avg_response_time_ms",
        "timestamp",
    )
    list_filter = ("http_method", "application")
    search_fields = ("endpoint",)
    ordering = ("-timestamp",)
