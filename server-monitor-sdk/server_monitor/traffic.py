"""Thread-safe HTTP API traffic and response-time aggregator for server-monitor-sdk."""

from datetime import datetime, timezone
import threading

DEFAULT_EXCLUDED_PATHS = (
    "/health",
    "/health/",
    "/metrics",
    "/metrics/",
    "/api/v1/monitoring/metrics/",
    "/api/v1/monitoring/traffic/",
)


class TrafficAggregator:
    """Aggregates incoming HTTP requests per (method, endpoint) between flush intervals."""

    def __init__(self, excluded_paths: tuple[str, ...] | list[str] = DEFAULT_EXCLUDED_PATHS) -> None:
        self._lock = threading.Lock()
        self._excluded_paths = {str(p).strip() for p in excluded_paths if str(p).strip()}
        self._buckets: dict[tuple[str, str], dict] = {}

    def should_track(self, path: str) -> bool:
        normalized = (path or "/").split("?", 1)[0]
        return normalized not in self._excluded_paths

    def record_request(self, method: str, path: str, status_code: int, duration_ms: float) -> bool:
        """Record one completed HTTP request. Returns True if tracked, False if excluded."""
        clean_path = ((path or "/").split("?", 1)[0] or "/")[:255]
        if not self.should_track(clean_path):
            return False

        clean_method = str(method or "GET").strip().upper()[:10]
        latency = max(float(duration_ms), 0.0)
        code = int(status_code)

        key = (clean_method, clean_path)
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = {
                    "http_method": clean_method,
                    "endpoint": clean_path,
                    "total_requests": 0,
                    "success_2xx": 0,
                    "error_4xx": 0,
                    "error_5xx": 0,
                    "sum_ms": 0.0,
                    "min_ms": latency,
                    "max_ms": latency,
                }
                self._buckets[key] = bucket

            bucket["total_requests"] += 1
            if 200 <= code < 300:
                bucket["success_2xx"] += 1
            elif 400 <= code < 500:
                bucket["error_4xx"] += 1
            elif 500 <= code < 600:
                bucket["error_5xx"] += 1

            bucket["sum_ms"] += latency
            if latency < bucket["min_ms"]:
                bucket["min_ms"] = latency
            if latency > bucket["max_ms"]:
                bucket["max_ms"] = latency

        return True

    def flush(self) -> list[dict]:
        """Atomically drain accumulated buckets into backend-compatible payloads."""
        with self._lock:
            if not self._buckets:
                return []
            snapshot = list(self._buckets.values())
            self._buckets.clear()

        now_iso = datetime.now(timezone.utc).isoformat()
        results = []
        for b in snapshot:
            total = b["total_requests"]
            avg_ms = b["sum_ms"] / total if total > 0 else 0.0
            results.append(
                {
                    "http_method": b["http_method"],
                    "endpoint": b["endpoint"],
                    "total_requests": total,
                    "success_2xx": b["success_2xx"],
                    "error_4xx": b["error_4xx"],
                    "error_5xx": b["error_5xx"],
                    "avg_response_time_ms": round(avg_ms, 2),
                    "min_response_time_ms": round(b["min_ms"], 2),
                    "max_response_time_ms": round(b["max_ms"], 2),
                    "timestamp": now_iso,
                }
            )
        return results
