"""Unit tests for server-monitor-sdk (with mocked HTTP requests)."""

import time
import unittest
from unittest.mock import MagicMock, patch

import requests

from server_monitor import (
    DjangoMonitorMiddleware,
    HttpTransport,
    MetricCollector,
    MonitorConfig,
    MonitorConfigError,
    ServerMonitorClient,
    TrafficAggregator,
)


VALID_APP_ID = "11111111-1111-1111-1111-111111111111"
VALID_API_KEY = "sm_test1234.super_secret_token_value"


class MonitorConfigTests(unittest.TestCase):
    def test_valid_config_and_masked_repr(self):
        cfg = MonitorConfig(
            application_id=VALID_APP_ID,
            api_key=VALID_API_KEY,
            api_base_url="http://localhost:8000/",
        )
        self.assertEqual(cfg.ingest_url, "http://localhost:8000/api/v1/monitoring/metrics/")
        self.assertNotIn(VALID_API_KEY, repr(cfg))
        self.assertTrue(cfg.masked_api_key().endswith("***"))

    def test_invalid_config_raises_error(self):
        with self.assertRaises(MonitorConfigError):
            MonitorConfig(application_id="not-a-uuid", api_key=VALID_API_KEY)

        with self.assertRaises(MonitorConfigError):
            MonitorConfig(application_id=VALID_APP_ID, api_key="")

        with self.assertRaises(MonitorConfigError):
            MonitorConfig(
                application_id=VALID_APP_ID,
                api_key=VALID_API_KEY,
                api_base_url="ftp://invalid-scheme",
            )

        with self.assertRaises(MonitorConfigError):
            MonitorConfig(
                application_id=VALID_APP_ID,
                api_key=VALID_API_KEY,
                interval_seconds=0.2,
            )


class MetricCollectorTests(unittest.TestCase):
    def test_collect_application_and_host_payload_format(self):
        collector = MetricCollector(cpu_interval=0.0)
        for scope in ("APPLICATION", "HOST"):
            payload = collector.collect(scope=scope)
            self.assertEqual(payload["metric_scope"], scope)
            self.assertGreaterEqual(payload["cpu_percent"], 0.0)
            self.assertLessEqual(payload["cpu_percent"], 100.0)
            self.assertGreaterEqual(payload["ram_used_mb"], 0.0)
            self.assertGreaterEqual(payload["ram_percent"], 0.0)
            self.assertLessEqual(payload["ram_percent"], 100.0)
            self.assertGreater(payload["ram_total_mb"], 0.0)
            self.assertGreaterEqual(payload["ram_available_mb"], 0.0)
            self.assertIn("timestamp", payload)


class TransportAndClientTests(unittest.TestCase):
    def setUp(self):
        self.config = MonitorConfig(
            application_id=VALID_APP_ID,
            api_key=VALID_API_KEY,
            api_base_url="http://localhost:8000",
            interval_seconds=1.0,
            timeout_seconds=2.0,
        )

    def test_collect_and_send_success_headers_and_payload(self):
        mock_session = MagicMock()
        mock_response = MagicMock(status_code=201)
        mock_session.post.return_value = mock_response

        transport = HttpTransport()
        transport._session = mock_session

        client = ServerMonitorClient(
            config=self.config,
            collector=MetricCollector(cpu_interval=0.0),
            transport=transport,
        )
        result = client.collect_and_send()

        self.assertTrue(result.success)
        self.assertEqual(result.status_code, 201)

        call_kwargs = mock_session.post.call_args.kwargs
        self.assertEqual(
            mock_session.post.call_args.args[0],
            "http://localhost:8000/api/v1/monitoring/metrics/",
        )
        self.assertEqual(call_kwargs["headers"]["X-Application-ID"], VALID_APP_ID)
        self.assertEqual(call_kwargs["headers"]["X-API-Key"], VALID_API_KEY)
        self.assertEqual(call_kwargs["timeout"], 2.0)
        self.assertEqual(call_kwargs["json"]["metric_scope"], "APPLICATION")

    def test_failed_api_response_and_timeout_do_not_crash(self):
        mock_session = MagicMock()
        transport = HttpTransport()
        transport._session = mock_session

        client = ServerMonitorClient(
            config=self.config,
            collector=MetricCollector(cpu_interval=0.0),
            transport=transport,
        )

        # HTTP 401
        mock_session.post.return_value = MagicMock(status_code=401)
        res_401 = client.collect_and_send()
        self.assertFalse(res_401.success)
        self.assertEqual(res_401.status_code, 401)

        # Timeout
        mock_session.post.side_effect = requests.Timeout("timed out")
        res_timeout = client.collect_and_send()
        self.assertFalse(res_timeout.success)
        self.assertEqual(res_timeout.error, "Request timed out")

        # ConnectionError
        mock_session.post.side_effect = requests.ConnectionError("refused")
        res_conn = client.collect_and_send()
        self.assertFalse(res_conn.success)
        self.assertEqual(res_conn.error, "Connection error")

    def test_start_stop_and_duplicate_worker_prevention(self):
        mock_transport = MagicMock()
        client = ServerMonitorClient(
            config=self.config,
            collector=MetricCollector(cpu_interval=0.0),
            transport=mock_transport,
        )
        self.assertTrue(client.start())
        self.assertTrue(client.is_running)
        # Second start() must be a safe no-op
        self.assertFalse(client.start())

        time.sleep(0.05)
        client.stop()
        self.assertFalse(client.is_running)
        mock_transport.close.assert_called()

    def test_disabled_monitoring_does_not_start(self):
        disabled_cfg = MonitorConfig(
            application_id=VALID_APP_ID,
            api_key=VALID_API_KEY,
            enabled=False,
        )
        client = ServerMonitorClient(config=disabled_cfg)
        self.assertFalse(client.start())
        self.assertFalse(client.is_running)


class TrafficMonitoringTests(unittest.TestCase):
    def test_traffic_aggregator_counts_classifies_and_excludes_health(self):
        agg = TrafficAggregator()
        self.assertFalse(agg.record_request("GET", "/health", 200, 1.5))
        self.assertTrue(agg.record_request("GET", "/api/items?page=1", 200, 10.0))
        self.assertTrue(agg.record_request("GET", "/api/items?page=2", 404, 30.0))
        self.assertTrue(agg.record_request("POST", "/api/items", 500, 50.0))

        buckets = agg.flush()
        self.assertEqual(len(buckets), 2)
        by_key = {(b["http_method"], b["endpoint"]): b for b in buckets}

        get_bucket = by_key[("GET", "/api/items")]
        self.assertEqual(get_bucket["total_requests"], 2)
        self.assertEqual(get_bucket["success_2xx"], 1)
        self.assertEqual(get_bucket["error_4xx"], 1)
        self.assertEqual(get_bucket["error_5xx"], 0)
        self.assertEqual(get_bucket["avg_response_time_ms"], 20.0)
        self.assertEqual(get_bucket["min_response_time_ms"], 10.0)
        self.assertEqual(get_bucket["max_response_time_ms"], 30.0)

        # Flush clears buckets
        self.assertEqual(agg.flush(), [])

    def test_django_middleware_records_and_flushes_traffic(self):
        mock_session = MagicMock()
        mock_session.post.return_value = MagicMock(status_code=201)
        transport = HttpTransport()
        transport._session = mock_session

        cfg = MonitorConfig(
            application_id=VALID_APP_ID,
            api_key=VALID_API_KEY,
            api_base_url="http://localhost:8000",
            enabled=True,
        )
        client = ServerMonitorClient(
            config=cfg,
            collector=MetricCollector(cpu_interval=0.0),
            transport=transport,
        )
        with patch.object(client, "start", return_value=True):
            mw = DjangoMonitorMiddleware(
                lambda req: MagicMock(status_code=201),
                client=client,
            )

        req = MagicMock(method="POST", path="/api/orders")
        mw(req)
        res = client.flush_traffic()
        self.assertTrue(res.success)
        self.assertEqual(
            mock_session.post.call_args.args[0],
            "http://localhost:8000/api/v1/monitoring/traffic/",
        )
        sent_metrics = mock_session.post.call_args.kwargs["json"]["metrics"]
        self.assertEqual(sent_metrics[0]["http_method"], "POST")
        self.assertEqual(sent_metrics[0]["endpoint"], "/api/orders")
        self.assertEqual(sent_metrics[0]["success_2xx"], 1)


if __name__ == "__main__":
    unittest.main()
