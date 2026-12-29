"""Lightweight framework integrations for Django, Flask, and FastAPI."""

import logging
import time

from .client import ServerMonitorClient
from .config import MonitorConfig

logger = logging.getLogger("server_monitor")


def _ensure_client(config_or_client) -> ServerMonitorClient:
    if isinstance(config_or_client, ServerMonitorClient):
        return config_or_client
    if isinstance(config_or_client, MonitorConfig):
        return ServerMonitorClient(config=config_or_client)
    if isinstance(config_or_client, dict):
        return ServerMonitorClient(config=MonitorConfig(**config_or_client))
    raise TypeError("Expected ServerMonitorClient, MonitorConfig, or dict.")


class DjangoMonitorMiddleware:
    """Django middleware that starts background CPU/RAM monitoring safely.

    Configure SERVER_MONITOR_CONFIG in Django settings.py:
        SERVER_MONITOR_CONFIG = {
            "application_id": "...",
            "api_key": "...",
            "api_base_url": "http://localhost:8000",
        }
    """

    def __init__(self, get_response, client: ServerMonitorClient | None = None) -> None:
        self.get_response = get_response
        self.client = client

        if self.client is None:
            try:
                from django.conf import settings  # pylint: disable=import-outside-toplevel

                raw_cfg = getattr(settings, "SERVER_MONITOR_CONFIG", None)
                if raw_cfg:
                    self.client = _ensure_client(raw_cfg)
            except Exception as exc:
                logger.warning("DjangoMonitorMiddleware could not load settings: %s", exc)

        if self.client is not None:
            try:
                self.client.start()
            except Exception as exc:
                logger.warning("Failed to start Django monitoring client: %s", exc)

    def __call__(self, request):
        if self.client is None:
            return self.get_response(request)

        start = time.perf_counter()
        status_code = 500
        try:
            response = self.get_response(request)
            status_code = getattr(response, "status_code", 200)
            return response
        finally:
            duration_ms = (time.perf_counter() - start) * 1000.0
            try:
                self.client.record_request(
                    method=getattr(request, "method", "GET"),
                    path=getattr(request, "path", "/"),
                    status_code=status_code,
                    duration_ms=duration_ms,
                )
            except Exception:
                pass


def init_flask_monitoring(app, config_or_client) -> ServerMonitorClient:
    """Attach and start ServerMonitorClient on a Flask application."""
    client = _ensure_client(config_or_client)
    if not hasattr(app, "extensions") or app.extensions is None:
        app.extensions = {}
    app.extensions["server_monitor"] = client

    from flask import g, request  # pylint: disable=import-outside-toplevel

    @app.before_request
    def _sm_before_request() -> None:
        g._sm_start_time = time.perf_counter()

    @app.after_request
    def _sm_after_request(response):
        start = getattr(g, "_sm_start_time", None)
        if start is not None:
            duration_ms = (time.perf_counter() - start) * 1000.0
            try:
                client.record_request(
                    method=request.method,
                    path=request.path,
                    status_code=response.status_code,
                    duration_ms=duration_ms,
                )
            except Exception:
                pass
        return response

    client.start()
    return client


def register_fastapi_monitoring(app, config_or_client) -> ServerMonitorClient:
    """Attach ServerMonitorClient to FastAPI HTTP middleware and lifecycle events."""
    client = _ensure_client(config_or_client)
    app.state.server_monitor = client

    @app.middleware("http")
    async def _sm_http_middleware(request, call_next):
        start = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            duration_ms = (time.perf_counter() - start) * 1000.0
            try:
                client.record_request(
                    method=request.method,
                    path=request.url.path,
                    status_code=status_code,
                    duration_ms=duration_ms,
                )
            except Exception:
                pass

    @app.on_event("startup")
    def _start_monitoring() -> None:
        client.start()

    @app.on_event("shutdown")
    def _stop_monitoring() -> None:
        client.stop()

    return client
