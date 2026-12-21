"""Non-database unit tests for psutil collection, metric validation, API key auth, and URLs."""

import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import django
from django.test import RequestFactory
from django.urls import resolve, reverse
from rest_framework.exceptions import AuthenticationFailed

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
django.setup()

from apps.applications.services import assign_new_api_key  # noqa: E402
from apps.monitoring.authentication import ApplicationApiKeyAuthentication  # noqa: E402
from apps.monitoring.collector import collect_host_metrics, collect_process_metrics  # noqa: E402
from apps.monitoring.serializers import MetricIngestSerializer  # noqa: E402
from apps.monitoring.views import CollectSampleView, LatestMetricView, MetricHistoryView, MetricListCreateView  # noqa: E402


class MonitoringNonDBTests(unittest.TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_collect_host_metrics_returns_valid_structure(self):
        sample = collect_host_metrics(cpu_interval=0.0)
        self.assertEqual(sample["metric_scope"], "HOST")
        self.assertGreaterEqual(sample["cpu_percent"], 0.0)
        self.assertLessEqual(sample["cpu_percent"], 100.0)
        self.assertGreater(sample["ram_total_mb"], 0.0)
        self.assertGreaterEqual(sample["ram_used_mb"], 0.0)
        self.assertGreaterEqual(sample["ram_available_mb"], 0.0)
        self.assertGreaterEqual(sample["ram_percent"], 0.0)
        self.assertLessEqual(sample["ram_percent"], 100.0)
        self.assertIn("timestamp", sample)

    def test_collect_process_metrics_returns_application_scope(self):
        sample = collect_process_metrics(cpu_interval=0.0)
        self.assertEqual(sample["metric_scope"], "APPLICATION")
        self.assertGreaterEqual(sample["cpu_percent"], 0.0)
        self.assertLessEqual(sample["cpu_percent"], 100.0)
        self.assertGreater(sample["ram_used_mb"], 0.0)
        self.assertIn("timestamp", sample)

    def test_metric_ingest_serializer_validation(self):
        bad_cpu = MetricIngestSerializer(
            data={"cpu_percent": 150.0, "ram_used_mb": 512, "ram_percent": 50.0}
        )
        self.assertFalse(bad_cpu.is_valid())
        self.assertIn("cpu_percent", bad_cpu.errors)

        bad_ram = MetricIngestSerializer(
            data={
                "cpu_percent": 25.0,
                "ram_used_mb": 9000,
                "ram_total_mb": 8192,
                "ram_percent": 80.0,
            }
        )
        self.assertFalse(bad_ram.is_valid())
        self.assertIn("ram_used_mb", bad_ram.errors)

        valid = MetricIngestSerializer(
            data={
                "metric_scope": "APPLICATION",
                "cpu_percent": 32.5,
                "ram_used_mb": 256.0,
                "ram_available_mb": 4096.0,
                "ram_total_mb": 8192.0,
                "ram_percent": 3.1,
            }
        )
        self.assertTrue(valid.is_valid(), valid.errors)

    def test_api_key_auth_rejects_incomplete_or_malformed_headers(self):
        auth = ApplicationApiKeyAuthentication()
        req = self.factory.post("/api/v1/monitoring/metrics/", HTTP_X_APPLICATION_ID="not-a-uuid", HTTP_X_API_KEY="sm_abc")
        with self.assertRaises(AuthenticationFailed):
            auth.authenticate(req)

        req_partial = self.factory.post("/api/v1/monitoring/metrics/", HTTP_X_API_KEY="sm_abc")
        with self.assertRaises(AuthenticationFailed):
            auth.authenticate(req_partial)

    def test_api_key_auth_validates_and_rejects_inactive_app(self):
        auth = ApplicationApiKeyAuthentication()
        fake_owner = SimpleNamespace(id=1, username="alice")
        fake_app = SimpleNamespace(
            app_id="11111111-1111-1111-1111-111111111111",
            owner=fake_owner,
            is_active=True,
            api_key_prefix="",
            api_key_hash="",
            api_key_created_at=None,
        )
        raw_key = assign_new_api_key(fake_app, save=False)

        with patch("apps.monitoring.authentication.ManagedApplication.objects") as mock_mgr:
            mock_mgr.select_related.return_value.get.return_value = fake_app

            ok_req = self.factory.post(
                "/api/v1/monitoring/metrics/",
                HTTP_X_APPLICATION_ID=fake_app.app_id,
                HTTP_X_API_KEY=raw_key,
            )
            user, app = auth.authenticate(ok_req)
            self.assertEqual(user, fake_owner)
            self.assertEqual(app, fake_app)

            bad_key_req = self.factory.post(
                "/api/v1/monitoring/metrics/",
                HTTP_X_APPLICATION_ID=fake_app.app_id,
                HTTP_X_API_KEY="sm_wrong.key",
            )
            with self.assertRaises(AuthenticationFailed):
                auth.authenticate(bad_key_req)

            fake_app.is_active = False
            inactive_req = self.factory.post(
                "/api/v1/monitoring/metrics/",
                HTTP_X_APPLICATION_ID=fake_app.app_id,
                HTTP_X_API_KEY=raw_key,
            )
            with self.assertRaises(AuthenticationFailed):
                auth.authenticate(inactive_req)

    def test_monitoring_urls_resolve(self):
        self.assertEqual(resolve(reverse("monitoring:metric-list-create")).func.view_class, MetricListCreateView)
        self.assertEqual(resolve(reverse("monitoring:metric-latest")).func.view_class, LatestMetricView)
        self.assertEqual(resolve(reverse("monitoring:metric-history")).func.view_class, MetricHistoryView)
        self.assertEqual(resolve(reverse("monitoring:metric-collect-sample")).func.view_class, CollectSampleView)


if __name__ == "__main__":
    unittest.main()
