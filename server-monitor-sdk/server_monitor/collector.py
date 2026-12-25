"""CPU and RAM metric collector using psutil."""

from datetime import datetime, timezone
import psutil

BYTES_PER_MB = 1024 * 1024


class MetricCollector:
    """Collects CPU and memory telemetry matching the backend ingestion schema."""

    def __init__(self, cpu_interval: float = 0.1) -> None:
        self.cpu_interval = cpu_interval

    def collect(self, scope: str = "APPLICATION") -> dict:
        """Collect either process-level (APPLICATION) or host-level (HOST) metrics."""
        normalized_scope = str(scope or "APPLICATION").upper()
        if normalized_scope == "HOST":
            return self._collect_host()
        return self._collect_application()

    def _collect_host(self) -> dict:
        cpu_percent = float(psutil.cpu_percent(interval=self.cpu_interval))
        vm = psutil.virtual_memory()
        return {
            "metric_scope": "HOST",
            "cpu_percent": round(min(max(cpu_percent, 0.0), 100.0), 2),
            "ram_used_mb": round(vm.used / BYTES_PER_MB, 2),
            "ram_percent": round(min(max(float(vm.percent), 0.0), 100.0), 2),
            "ram_available_mb": round(vm.available / BYTES_PER_MB, 2),
            "ram_total_mb": round(vm.total / BYTES_PER_MB, 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    def _collect_application(self) -> dict:
        proc = psutil.Process()
        logical_cores = psutil.cpu_count(logical=True) or 1
        raw_cpu = float(proc.cpu_percent(interval=self.cpu_interval))
        normalized_cpu = min(max(raw_cpu / logical_cores, 0.0), 100.0)

        mem_info = proc.memory_info()
        vm = psutil.virtual_memory()
        return {
            "metric_scope": "APPLICATION",
            "cpu_percent": round(normalized_cpu, 2),
            "ram_used_mb": round(mem_info.rss / BYTES_PER_MB, 2),
            "ram_percent": round(min(max(float(proc.memory_percent()), 0.0), 100.0), 2),
            "ram_available_mb": round(vm.available / BYTES_PER_MB, 2),
            "ram_total_mb": round(vm.total / BYTES_PER_MB, 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
