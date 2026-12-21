"""Reusable psutil-based CPU and RAM collection service.

Designed to keep host-level measurements explicitly separate from
application/process-level measurements and to share a consistent payload
schema with the upcoming server-monitor-sdk package.
"""

from datetime import datetime, timezone
import psutil

BYTES_PER_MB = 1024 * 1024


def collect_host_metrics(cpu_interval: float = 0.1) -> dict:
    """Collect host-wide CPU and virtual memory metrics."""
    cpu_percent = float(psutil.cpu_percent(interval=cpu_interval))
    vm = psutil.virtual_memory()

    return {
        "metric_scope": "HOST",
        "cpu_percent": round(min(max(cpu_percent, 0.0), 100.0), 2),
        "ram_total_mb": round(vm.total / BYTES_PER_MB, 2),
        "ram_used_mb": round(vm.used / BYTES_PER_MB, 2),
        "ram_available_mb": round(vm.available / BYTES_PER_MB, 2),
        "ram_percent": round(min(max(float(vm.percent), 0.0), 100.0), 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def collect_process_metrics(pid: int | None = None, cpu_interval: float = 0.1) -> dict:
    """Collect process-level CPU and memory metrics for a specific PID (defaults to current process)."""
    proc = psutil.Process(pid)
    logical_cores = psutil.cpu_count(logical=True) or 1
    raw_cpu = float(proc.cpu_percent(interval=cpu_interval))
    normalized_cpu = min(max(raw_cpu / logical_cores, 0.0), 100.0)

    mem_info = proc.memory_info()
    vm = psutil.virtual_memory()

    return {
        "metric_scope": "APPLICATION",
        "cpu_percent": round(normalized_cpu, 2),
        "ram_total_mb": round(vm.total / BYTES_PER_MB, 2),
        "ram_used_mb": round(mem_info.rss / BYTES_PER_MB, 2),
        "ram_available_mb": round(vm.available / BYTES_PER_MB, 2),
        "ram_percent": round(min(max(float(proc.memory_percent()), 0.0), 100.0), 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
