"""Serializers for ServerNode and ManagedApplication."""

from rest_framework import serializers

from .models import ManagedApplication, ServerNode


class ServerNodeSerializer(serializers.ModelSerializer):
    """Serializer for ServerNode CRUD operations."""

    applications_count = serializers.IntegerField(source="applications.count", read_only=True)

    class Meta:
        model = ServerNode
        fields = (
            "id",
            "name",
            "host_ip",
            "prometheus_instance",
            "cpu_cores",
            "total_ram_mb",
            "status",
            "last_seen_at",
            "created_at",
            "applications_count",
        )
        read_only_fields = ("id", "last_seen_at", "created_at", "applications_count")


class ManagedApplicationSerializer(serializers.ModelSerializer):
    """Serializer for ManagedApplication CRUD operations."""

    server_node_name = serializers.CharField(source="server_node.name", read_only=True, default=None)

    class Meta:
        model = ManagedApplication
        fields = (
            "id",
            "name",
            "swarm_service_name",
            "server_node",
            "server_node_name",
            "health_check_url",
            "health_status",
            "current_replicas",
            "desired_replicas",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "server_node_name", "created_at", "updated_at")
