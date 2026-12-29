"""External FastAPI sample application integrated with server-monitor-sdk."""

import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from server_monitor import MonitorConfig, register_fastapi_monitoring

load_dotenv(Path(__file__).resolve().parent / ".env")


def create_app() -> FastAPI:
    app = FastAPI(title="FastAPI Sample Service")

    config = MonitorConfig(
        application_id=os.environ.get("MONITOR_APP_ID", "00000000-0000-0000-0000-000000000003"),
        api_key=os.environ.get("MONITOR_API_KEY", "sm_sample.placeholder_key"),
        api_base_url=os.environ.get("MONITOR_API_URL", "http://localhost:8000"),
        interval_seconds=float(os.environ.get("MONITOR_INTERVAL_SECONDS", "15")),
        metric_scope=os.environ.get("MONITOR_METRIC_SCOPE", "APPLICATION"),
        enabled=os.environ.get("MONITOR_ENABLED", "True").lower() in ("1", "true", "yes"),
    )

    register_fastapi_monitoring(app, config)

    @app.get("/health")
    def health():
        return {
            "service": "fastapi-sample",
            "status": "ok",
            "monitoring_active": app.state.server_monitor.is_running,
        }

    @app.get("/api/work")
    def work():
        total = sum(i * i for i in range(1000))
        return {"service": "fastapi-sample", "computed": total}

    return app


app = create_app()
