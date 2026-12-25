"""Example Flask integration for server-monitor-sdk."""

import os
from flask import Flask
from server_monitor import MonitorConfig, init_flask_monitoring

app = Flask(__name__)

config = MonitorConfig(
    application_id=os.environ.get("MONITOR_APP_ID", "00000000-0000-0000-0000-000000000000"),
    api_key=os.environ.get("MONITOR_API_KEY", "sm_your_api_key"),
    api_base_url=os.environ.get("MONITOR_API_URL", "http://localhost:8000"),
    interval_seconds=15.0,
    metric_scope="APPLICATION",
)

monitor_client = init_flask_monitoring(app, config)


@app.route("/health")
def health():
    return {"status": "ok", "monitoring_active": monitor_client.is_running}


if __name__ == "__main__":
    try:
        app.run(port=5001)
    finally:
        monitor_client.stop()
