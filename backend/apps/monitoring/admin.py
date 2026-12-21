from django.contrib import admin

from .models import ApplicationMetric


@admin.register(ApplicationMetric)
class ApplicationMetricAdmin(admin.ModelAdmin):
    list_display = ("application", "metric_scope", "cpu_percent", "ram_percent", "ram_used_mb", "timestamp")
    list_filter = ("metric_scope", "application")
    ordering = ("-timestamp",)
