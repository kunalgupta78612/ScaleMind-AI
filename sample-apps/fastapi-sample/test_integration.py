"""Integration tests for the external FastAPI sample application (HTTP mocked)."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

SAMPLE_DIR = Path(__file__).resolve().parent
if str(SAMPLE_DIR) not in sys.path:
    sys.path.insert(0, str(SAMPLE_DIR))

os.environ["MONITOR_APP_ID"] = "33333333-3333-3333-3333-333333333333"
os.environ["MONITOR_API_KEY"] = "sm_fastapi.test_key_value"
os.environ["MONITOR_ENABLED"] = "True"

from app import create_app  # noqa: E402


class FastAPISampleIntegrationTests(unittest.TestCase):
    @patch("server_monitor.transport.requests.Session.post")
    def test_fastapi_startup_shutdown_and_metric_send(self, mock_post):
        mock_post.return_value = MagicMock(status_code=201)
        fastapi_app = create_app()

        with TestClient(fastapi_app) as client:
            sdk_client = fastapi_app.state.server_monitor
            self.assertTrue(sdk_client.is_running)

            health_resp = client.get("/health")
            self.assertEqual(health_resp.status_code, 200)
            self.assertTrue(health_resp.json()["monitoring_active"])

            work_resp = client.get("/api/work")
            self.assertEqual(work_resp.status_code, 200)

            result = sdk_client.collect_and_send()
            self.assertTrue(result.success)
            self.assertEqual(
                mock_post.call_args.kwargs["headers"]["X-Application-ID"],
                "33333333-3333-3333-3333-333333333333",
            )
            self.assertEqual(
                mock_post.call_args.kwargs["headers"]["X-API-Key"],
                "sm_fastapi.test_key_value",
            )

        # Shutdown event stops monitoring worker automatically
        self.assertFalse(fastapi_app.state.server_monitor.is_running)


if __name__ == "__main__":
    unittest.main()
