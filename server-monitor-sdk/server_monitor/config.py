"""Configuration model and validation for server-monitor-sdk."""

import uuid
from dataclasses import dataclass, field


class MonitorConfigError(ValueError):
    """Raised when SDK configuration is invalid."""


@dataclass
class MonitorConfig:
    """Configuration for connecting an application to the monitoring backend."""

    application_id: str
    api_key: str = field(repr=False)
    api_base_url: str = "http://localhost:8000"
    interval_seconds: float = 15.0
    timeout_seconds: float = 5.0
    metric_scope: str = "APPLICATION"
    enabled: bool = True

    def __post_init__(self) -> None:
        if not self.application_id or not str(self.application_id).strip():
            raise MonitorConfigError("application_id is required.")
        try:
            self.application_id = str(uuid.UUID(str(self.application_id).strip()))
        except ValueError as exc:
            raise MonitorConfigError("application_id must be a valid UUID string.") from exc

        if not self.api_key or not str(self.api_key).strip():
            raise MonitorConfigError("api_key is required.")
        self.api_key = str(self.api_key).strip()

        base = str(self.api_base_url or "").strip().rstrip("/")
        if not (base.startswith("http://") or base.startswith("https://")):
            raise MonitorConfigError("api_base_url must start with 'http://' or 'https://'.")
        self.api_base_url = base

        if self.interval_seconds < 1.0:
            raise MonitorConfigError("interval_seconds must be at least 1.0.")
        if self.timeout_seconds <= 0:
            raise MonitorConfigError("timeout_seconds must be greater than 0.")

        scope = str(self.metric_scope or "").upper()
        if scope not in ("APPLICATION", "HOST"):
            raise MonitorConfigError("metric_scope must be 'APPLICATION' or 'HOST'.")
        self.metric_scope = scope

    @property
    def ingest_url(self) -> str:
        """Return the full CPU/RAM metric ingestion endpoint URL."""
        if self.api_base_url.endswith("/api/v1"):
            return f"{self.api_base_url}/monitoring/metrics/"
        return f"{self.api_base_url}/api/v1/monitoring/metrics/"

    @property
    def traffic_ingest_url(self) -> str:
        """Return the full API traffic & response-time ingestion endpoint URL."""
        if self.api_base_url.endswith("/api/v1"):
            return f"{self.api_base_url}/monitoring/traffic/"
        return f"{self.api_base_url}/api/v1/monitoring/traffic/"

    def masked_api_key(self) -> str:
        """Return a safe masked representation of the API key for diagnostics."""
        if len(self.api_key) <= 8:
            return "***"
        return f"{self.api_key[:6]}...***"
