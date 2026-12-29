"""External Flask sample application integrated with server-monitor-sdk."""

import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, jsonify
from server_monitor import MonitorConfig, init_flask_monitoring

load_dotenv(Path(__file__).resolve().parent / ".env")


def create_app(start_monitoring: bool = True) -> Flask:
    app = Flask(__name__)

    config = MonitorConfig(
        application_id=os.environ.get("MONITOR_APP_ID", "00000000-0000-0000-0000-000000000002"),
        api_key=os.environ.get("MONITOR_API_KEY", "sm_sample.placeholder_key"),
        api_base_url=os.environ.get("MONITOR_API_URL", "http://localhost:8000"),
        interval_seconds=float(os.environ.get("MONITOR_INTERVAL_SECONDS", "15")),
        metric_scope=os.environ.get("MONITOR_METRIC_SCOPE", "APPLICATION"),
        enabled=start_monitoring
        and os.environ.get("MONITOR_ENABLED", "True").lower() in ("1", "true", "yes"),
    )

    init_flask_monitoring(app, config)

    @app.route("/health")
    def health():
        client = app.extensions["server_monitor"]
        return jsonify(
            {
                "service": "flask-sample",
                "status": "ok",
                "monitoring_active": client.is_running,
            }
        )

    @app.route("/api/work")
    def work():
        total = sum(i * i for i in range(1000))
        return jsonify({"service": "flask-sample", "computed": total})

    return app


app = create_app(start_monitoring=False)

if __name__ == "__main__":
    live_app = create_app(start_monitoring=True)
    client = live_app.extensions["server_monitor"]
    try:
        live_app.run(host="127.0.0.1", port=5001)
    finally:
        client.stop()
