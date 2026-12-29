"""server-monitor-sdk: Lightweight Python monitoring SDK."""

from .client import ServerMonitorClient
from .collector import MetricCollector
from .config import MonitorConfig, MonitorConfigError
from .middleware import (
    DjangoMonitorMiddleware,
    init_flask_monitoring,
    register_fastapi_monitoring,
)
from .transport import HttpTransport, TransportResult
from .traffic import TrafficAggregator

__all__ = [
    "MonitorConfig",
    "MonitorConfigError",
    "MetricCollector",
    "TrafficAggregator",
    "HttpTransport",
    "TransportResult",
    "ServerMonitorClient",
    "DjangoMonitorMiddleware",
    "init_flask_monitoring",
    "register_fastapi_monitoring",
]
__version__ = "0.1.0"
