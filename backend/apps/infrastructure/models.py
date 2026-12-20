"""Models for managed server nodes and registered applications."""

import uuid

from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models

from apps.core.models import TimeStampedModel

SWARM_SERVICE_NAME_VALIDATOR = RegexValidator(
    regex=r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$",
    message=(
        "Swarm service name must start with an alphanumeric character and "
        "contain only letters, digits, dots, underscores, or hyphens."
    ),
)


class ServerNode(models.Model):
    """Represents a monitored host/VM running Node Exporter and/or Docker Swarm."""

    class Status(models.TextChoices):
        ONLINE = "ONLINE", "Online"
        OFFLINE = "OFFLINE", "Offline"
        DEGRADED = "DEGRADED", "Degraded"

    name = models.CharField(max_length=120, unique=True)
    host_ip = models.GenericIPAddressField()
    prometheus_instance = models.CharField(
        max_length=255,
        unique=True,
        help_text="Prometheus instance label (e.g., node-exporter:9100).",
    )
    cpu_cores = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total_ram_mb = models.PositiveIntegerField(validators=[MinValueValidator(128)])
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ONLINE,
    )
    last_seen_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.host_ip})"


class ManagedApplication(TimeStampedModel):
    """Represents a registered application for monitoring and future scaling."""

    class HealthStatus(models.TextChoices):
        HEALTHY = "HEALTHY", "Healthy"
        UNHEALTHY = "UNHEALTHY", "Unhealthy"
        UNKNOWN = "UNKNOWN", "Unknown"

    class AppType(models.TextChoices):
        DJANGO = "DJANGO", "Django"
        FLASK = "FLASK", "Flask"
        FASTAPI = "FASTAPI", "FastAPI"
        NODEJS = "NODEJS", "Node.js"
        JAVA = "JAVA", "Java"
        OTHER = "OTHER", "Other"

    app_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True, default="")
    app_type = models.CharField(
        max_length=20,
        choices=AppType.choices,
        default=AppType.DJANGO,
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
        null=True,
        blank=True,
    )
    api_key_prefix = models.CharField(max_length=16, blank=True, default="")
    api_key_hash = models.CharField(max_length=128, blank=True, default="")
    api_key_created_at = models.DateTimeField(null=True, blank=True)

    # Optional Docker Swarm / ServerNode fields (used in infrastructure & V3/V4)
    swarm_service_name = models.CharField(
        max_length=120,
        unique=True,
        null=True,
        blank=True,
        validators=[SWARM_SERVICE_NAME_VALIDATOR],
        help_text="Optional Docker Swarm service name for container/scaling mapping.",
    )
    server_node = models.ForeignKey(
        ServerNode,
        on_delete=models.PROTECT,
        related_name="applications",
        null=True,
        blank=True,
    )
    health_check_url = models.URLField(max_length=500, blank=True, null=True)
    health_status = models.CharField(
        max_length=20,
        choices=HealthStatus.choices,
        default=HealthStatus.UNKNOWN,
    )
    current_replicas = models.PositiveIntegerField(default=1)
    desired_replicas = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at", "name"]

    @property
    def status(self) -> str:
        return "ACTIVE" if self.is_active else "INACTIVE"

    def __str__(self) -> str:
        return f"{self.name} ({self.app_id})"
