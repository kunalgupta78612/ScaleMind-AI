"""Main client and background monitoring worker for server-monitor-sdk."""

import atexit
import logging
import threading

from .collector import MetricCollector
from .config import MonitorConfig
from .traffic import TrafficAggregator
from .transport import HttpTransport, TransportResult

logger = logging.getLogger("server_monitor")


class ServerMonitorClient:
    """Thread-safe monitoring client that periodically reports CPU and RAM metrics."""

    def __init__(
        self,
        config: MonitorConfig | None = None,
        *,
        application_id: str | None = None,
        api_key: str | None = None,
        api_base_url: str = "http://localhost:8000",
        interval_seconds: float = 15.0,
        timeout_seconds: float = 5.0,
        metric_scope: str = "APPLICATION",
        enabled: bool = True,
        collector: MetricCollector | None = None,
        transport: HttpTransport | None = None,
        traffic_aggregator: TrafficAggregator | None = None,
    ) -> None:
        if config is None:
            config = MonitorConfig(
                application_id=application_id or "",
                api_key=api_key or "",
                api_base_url=api_base_url,
                interval_seconds=interval_seconds,
                timeout_seconds=timeout_seconds,
                metric_scope=metric_scope,
                enabled=enabled,
            )

        self.config = config
        self.collector = collector or MetricCollector()
        self.transport = transport or HttpTransport()
        self.traffic = traffic_aggregator or TrafficAggregator()

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._worker_thread: threading.Thread | None = None
        self._atexit_registered = False

    def _build_headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "X-Application-ID": self.config.application_id,
            "X-API-Key": self.config.api_key,
        }

    def record_request(self, method: str, path: str, status_code: int, duration_ms: float) -> bool:
        """Record an incoming HTTP request for traffic & latency aggregation."""
        if not self.config.enabled:
            return False
        return self.traffic.record_request(method, path, status_code, duration_ms)

    def flush_traffic(self) -> TransportResult | None:
        """Flush any accumulated HTTP traffic buckets to the backend."""
        if not self.config.enabled:
            return None
        buckets = self.traffic.flush()
        if not buckets:
            return None
        return self.transport.send_metrics(
            url=self.config.traffic_ingest_url,
            headers=self._build_headers(),
            payload={"metrics": buckets},
            timeout=self.config.timeout_seconds,
        )

    def collect_and_send(self) -> TransportResult:
        """Collect one CPU/RAM sample, send it, and flush accumulated API traffic."""
        if not self.config.enabled:
            return TransportResult(success=False, error="Monitoring disabled")

        try:
            payload = self.collector.collect(scope=self.config.metric_scope)
            result = self.transport.send_metrics(
                url=self.config.ingest_url,
                headers=self._build_headers(),
                payload=payload,
                timeout=self.config.timeout_seconds,
            )
            self.flush_traffic()
            return result
        except Exception as exc:
            logger.warning("Monitoring collection error (ignored): %s", type(exc).__name__)
            return TransportResult(success=False, error=str(exc))

    def _run_loop(self) -> None:
        logger.info(
            "Server monitoring worker started for app %s (scope=%s, interval=%.1fs).",
            self.config.application_id,
            self.config.metric_scope,
            self.config.interval_seconds,
        )
        while not self._stop_event.is_set():
            self.collect_and_send()
            self._stop_event.wait(self.config.interval_seconds)

    def start(self) -> bool:
        """Start the background monitoring thread safely (prevents duplicates)."""
        if not self.config.enabled:
            logger.info("Server monitoring is disabled by configuration.")
            return False

        with self._lock:
            if self._worker_thread is not None and self._worker_thread.is_alive():
                return False

            self._stop_event.clear()
            self._worker_thread = threading.Thread(
                target=self._run_loop,
                name=f"server-monitor-{self.config.application_id[:8]}",
                daemon=True,
            )
            self._worker_thread.start()

            if not self._atexit_registered:
                atexit.register(self.stop)
                self._atexit_registered = True

            return True

    def stop(self, timeout: float = 3.0) -> None:
        """Signal the background worker to stop and close HTTP resources."""
        with self._lock:
            self._stop_event.set()
            thread = self._worker_thread
            self._worker_thread = None

        if thread is not None and thread.is_alive():
            thread.join(timeout=timeout)
        self.transport.close()

    @property
    def is_running(self) -> bool:
        with self._lock:
            return self._worker_thread is not None and self._worker_thread.is_alive()

    def __enter__(self) -> "ServerMonitorClient":
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.stop()
