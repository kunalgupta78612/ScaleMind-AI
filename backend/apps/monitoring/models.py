"""Monitoring models for CPU and RAM telemetry."""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

    
class ApplicationMetric(models.Model):
    """Stores CPU and RAM utilization snapshots associated with a ManagedApplication."""

    class MetricScope(models.TextChoices):
        APPLICATION = "APPLICATION", "Application"
        HOST = "HOST", "Host"

    application = models.ForeignKey(
        "infrastructure.ManagedApplication",
        on_delete=models.CASCADE,
        related_name="metrics",
    )
    metric_scope = models.CharField(
        max_length=16,
        choices=MetricScope.choices,
        default=MetricScope.APPLICATION,
        help_text="Distinguishes process/application-level telemetry from host-level telemetry.",
    )
    cpu_percent = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
    )
    ram_used_mb = models.FloatField(validators=[MinValueValidator(0.0)])
    ram_percent = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
    )
    ram_available_mb = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0)],
    )
    ram_total_mb = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0)],
    )
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["application", "-timestamp"], name="idx_metric_app_ts"),
            models.Index(
                fields=["application", "metric_scope", "-timestamp"],
                name="idx_metric_app_scope_ts",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.application.name} [{self.metric_scope}] "
            f"CPU={self.cpu_percent:.1f}% RAM={self.ram_percent:.1f}% @ {self.timestamp.isoformat()}"
        )
