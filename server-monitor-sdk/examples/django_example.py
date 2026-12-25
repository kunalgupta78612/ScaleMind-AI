"""Example Django integration for server-monitor-sdk."""

import os

# 1. In your Django settings.py:
SERVER_MONITOR_CONFIG = {
    "application_id": os.environ.get("MONITOR_APP_ID", "00000000-0000-0000-0000-000000000000"),
    "api_key": os.environ.get("MONITOR_API_KEY", "sm_your_api_key"),
    "api_base_url": os.environ.get("MONITOR_API_URL", "http://localhost:8000"),
    "interval_seconds": 15.0,
    "metric_scope": "APPLICATION",
    "enabled": True,
}

# 2. Add "server_monitor.middleware.DjangoMonitorMiddleware" to MIDDLEWARE in settings.py:
MIDDLEWARE = [
    # ... existing Django middleware ...
    "server_monitor.middleware.DjangoMonitorMiddleware",
]
