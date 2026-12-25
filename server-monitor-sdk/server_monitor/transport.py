"""HTTP transport layer for sending metrics to the Django backend."""

from dataclasses import dataclass
import logging
import requests

logger = logging.getLogger("server_monitor")


@dataclass(frozen=True)
class TransportResult:
    success: bool
    status_code: int | None = None
    error: str | None = None


class HttpTransport:
    """Reusable HTTP transport backed by a persistent requests.Session."""

    def __init__(self) -> None:
        self._session = requests.Session()

    def send_metrics(
        self,
        url: str,
        headers: dict,
        payload: dict,
        timeout: float = 5.0,
    ) -> TransportResult:
        """Send metric JSON payload to the backend without exposing credentials."""
        try:
            response = self._session.post(
                url,
                json=payload,
                headers=headers,
                timeout=timeout,
            )
            if 200 <= response.status_code < 300:
                return TransportResult(success=True, status_code=response.status_code)

            if response.status_code in (401, 403):
                logger.warning(
                    "Metric ingestion rejected by backend (HTTP %s). Check Application ID, API Key, and app status.",
                    response.status_code,
                )
            else:
                logger.warning(
                    "Metric ingestion failed with HTTP %s.",
                    response.status_code,
                )
            return TransportResult(
                success=False,
                status_code=response.status_code,
                error=f"HTTP {response.status_code}",
            )
        except requests.Timeout:
            logger.warning("Metric ingestion timed out after %.1fs.", timeout)
            return TransportResult(success=False, error="Request timed out")
        except requests.ConnectionError:
            logger.warning("Could not connect to monitoring backend at %s.", url)
            return TransportResult(success=False, error="Connection error")
        except requests.RequestException as exc:
            logger.warning("Unexpected HTTP transport error: %s", type(exc).__name__)
            return TransportResult(success=False, error=str(exc))

    def close(self) -> None:
        """Close the underlying HTTP session."""
        try:
            self._session.close()
        except Exception:
            pass
