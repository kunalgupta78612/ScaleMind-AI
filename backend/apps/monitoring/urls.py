"""URL routes for monitoring metric ingestion and retrieval."""

from django.urls import path

from .views import (
    CollectSampleView,
    LatestMetricView,
    MetricHistoryView,
    MetricListCreateView,
    TrafficMetricListCreateView,
    TrafficSummaryView,
)

app_name = "monitoring"

urlpatterns = [
    path("metrics/", MetricListCreateView.as_view(), name="metric-list-create"),
    path("metrics/latest/", LatestMetricView.as_view(), name="metric-latest"),
    path("metrics/history/", MetricHistoryView.as_view(), name="metric-history"),
    path("metrics/collect-sample/", CollectSampleView.as_view(), name="metric-collect-sample"),
    path("traffic/", TrafficMetricListCreateView.as_view(), name="traffic-list-create"),
    path("traffic/summary/", TrafficSummaryView.as_view(), name="traffic-summary"),
]
