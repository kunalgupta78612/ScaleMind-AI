"""Integration tests for the external Flask sample application (HTTP mocked)."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

SAMPLE_DIR = Path(__file__).resolve().parent
if str(SAMPLE_DIR) not in sys.path:
    sys.path.insert(0, str(SAMPLE_DIR))

os.environ["MONITOR_APP_ID"] = "22222222-2222-2222-2222-222222222222"
os.environ["MONITOR_API_KEY"] = "sm_flask.test_key_value"
os.environ["MONITOR_ENABLED"] = "True"

from app import create_app  # noqa: E402


class FlaskSampleIntegrationTests(unittest.TestCase):
    @patch("server_monitor.transport.requests.Session.post")
    def test_flask_monitoring_lifecycle_and_routes(self, mock_post):
        mock_post.return_value = MagicMock(status_code=201)
        flask_app = create_app(start_monitoring=True)
        sdk_client = flask_app.extensions["server_monitor"]

        try:
            self.assertTrue(sdk_client.is_running)

            test_client = flask_app.test_client()
            health_resp = test_client.get("/health")
            self.assertEqual(health_resp.status_code, 200)
            self.assertTrue(health_resp.get_json()["monitoring_active"])

            work_resp = test_client.get("/api/work")
            self.assertEqual(work_resp.status_code, 200)

            result = sdk_client.collect_and_send()
            self.assertTrue(result.success)
            self.assertEqual(
                mock_post.call_args.kwargs["headers"]["X-Application-ID"],
                "22222222-2222-2222-2222-222222222222",
            )
            self.assertEqual(
                mock_post.call_args.kwargs["headers"]["X-API-Key"],
                "sm_flask.test_key_value",
            )
        finally:
            sdk_client.stop()
            self.assertFalse(sdk_client.is_running)


if __name__ == "__main__":
    unittest.main()
