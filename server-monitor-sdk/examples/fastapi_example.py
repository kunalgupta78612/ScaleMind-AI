"""Example FastAPI integration for server-monitor-sdk."""

import os
from fastapi import FastAPI
from server_monitor import MonitorConfig, register_fastapi_monitoring

app = FastAPI(title="Monitored FastAPI Service")

config = MonitorConfig(
    application_id=os.environ.get("MONITOR_APP_ID", "00000000-0000-0000-0000-000000000000"),
    api_key=os.environ.get("MONITOR_API_KEY", "sm_your_api_key"),
    api_base_url=os.environ.get("MONITOR_API_URL", "http://localhost:8000"),
    interval_seconds=15.0,
    metric_scope="APPLICATION",
)

register_fastapi_monitoring(app, config)


@app.get("/health")
def health():
    return {"status": "ok", "monitoring_active": app.state.server_monitor.is_running}
