"""Integration tests for the external Django sample application (HTTP mocked)."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

SAMPLE_DIR = Path(__file__).resolve().parent
if str(SAMPLE_DIR) not in sys.path:
    sys.path.insert(0, str(SAMPLE_DIR))

os.environ["DJANGO_SETTINGS_MODULE"] = "sample_project.settings"
os.environ["MONITOR_APP_ID"] = "11111111-1111-1111-1111-111111111111"
os.environ["MONITOR_API_KEY"] = "sm_django.test_key_value"
os.environ["MONITOR_ENABLED"] = "False"

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from server_monitor import MonitorConfig, ServerMonitorClient  # noqa: E402
from server_monitor.middleware import DjangoMonitorMiddleware  # noqa: E402


class DjangoSampleIntegrationTests(unittest.TestCase):
    def test_health_endpoint_responds(self):
        client = Client()
        resp = client.get("/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["service"], "django-sample")

    @patch("server_monitor.transport.requests.Session.post")
    def test_middleware_start_stop_and_metric_send(self, mock_post):
        mock_post.return_value = MagicMock(status_code=201)

        cfg = MonitorConfig(
            application_id="11111111-1111-1111-1111-111111111111",
            api_key="sm_django.test_key_value",
            api_base_url="http://localhost:8000",
            interval_seconds=10.0,
        )
        sdk_client = ServerMonitorClient(config=cfg)
        middleware = DjangoMonitorMiddleware(lambda req: "ok", client=sdk_client)

        try:
            self.assertTrue(sdk_client.is_running)
            self.assertEqual(middleware("dummy_request"), "ok")

            result = sdk_client.collect_and_send()
            self.assertTrue(result.success)
            self.assertEqual(result.status_code, 201)

            headers = mock_post.call_args.kwargs["headers"]
            payload = mock_post.call_args.kwargs["json"]
            self.assertEqual(headers["X-Application-ID"], cfg.application_id)
            self.assertEqual(headers["X-API-Key"], cfg.api_key)
            self.assertIn("cpu_percent", payload)
            self.assertIn("ram_percent", payload)
        finally:
            sdk_client.stop()
            self.assertFalse(sdk_client.is_running)


if __name__ == "__main__":
    unittest.main()
