# server-monitor-sdk

Lightweight Python monitoring SDK for the **AI-Powered Predictive Auto-Scaling System**. Collects CPU and RAM utilization via `psutil` and reports metrics to `POST /api/v1/monitoring/metrics/`.

---

## Installation

Install locally in editable mode from the project root:

```bash
pip install -e ./server-monitor-sdk
```

---

## Configuration

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `application_id` | `str` (UUID) | Required | Application ID generated in the platform |
| `api_key` | `str` | Required | One-time API Key generated in the platform |
| `api_base_url` | `str` | `http://localhost:8000` | Base URL of the Django monitoring backend |
| `interval_seconds` | `float` | `15.0` | Collection interval in seconds (`>= 1.0`) |
| `timeout_seconds` | `float` | `5.0` | HTTP request timeout in seconds |
| `metric_scope` | `str` | `"APPLICATION"` | `"APPLICATION"` (process) or `"HOST"` (machine) |
| `enabled` | `bool` | `True` | Set `False` to disable monitoring without removing code |

---

## Framework Examples

### Django (`settings.py`)
```python
SERVER_MONITOR_CONFIG = {
    "application_id": "your-app-uuid",
    "api_key": "sm_your_api_key",
    "api_base_url": "http://localhost:8000",
    "interval_seconds": 15.0,
    "metric_scope": "APPLICATION",
}

MIDDLEWARE = [
    # ...
    "server_monitor.middleware.DjangoMonitorMiddleware",
]
```

### Flask
```python
from flask import Flask
from server_monitor import MonitorConfig, init_flask_monitoring

app = Flask(__name__)
client = init_flask_monitoring(
    app,
    MonitorConfig(
        application_id="your-app-uuid",
        api_key="sm_your_api_key",
        api_base_url="http://localhost:8000",
    ),
)
```

### FastAPI
```python
from fastapi import FastAPI
from server_monitor import MonitorConfig, register_fastapi_monitoring

app = FastAPI()
register_fastapi_monitoring(
    app,
    MonitorConfig(
        application_id="your-app-uuid",
        api_key="sm_your_api_key",
        api_base_url="http://localhost:8000",
    ),
)
```

---

## Troubleshooting

- **HTTP 401 / 403**: Verify `application_id` and `api_key` match an **ACTIVE** application in the dashboard.
- **Connection error**: Ensure the Django backend is running and `api_base_url` is reachable from the monitored app.
- **No data on dashboard**: Confirm `enabled=True` and check application logs for `server_monitor` warnings.

## Security Considerations

- Store `application_id` and `api_key` in environment variables rather than committing them to source control.
- `MonitorConfig` masks `api_key` in `repr()` and the SDK never logs raw API keys.
- Monitoring failures are caught internally so they never crash the host application.
