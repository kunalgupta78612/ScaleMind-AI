from django.contrib import admin

from .models import ManagedApplication, ServerNode


@admin.register(ServerNode)
class ServerNodeAdmin(admin.ModelAdmin):
    list_display = ("name", "host_ip", "prometheus_instance", "cpu_cores", "total_ram_mb", "status", "last_seen_at")
    list_filter = ("status",)
    search_fields = ("name", "host_ip", "prometheus_instance")


@admin.register(ManagedApplication)
class ManagedApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "swarm_service_name",
        "server_node",
        "health_status",
        "current_replicas",
        "desired_replicas",
        "is_active",
    )
    list_filter = ("health_status", "is_active", "server_node")
    search_fields = ("name", "swarm_service_name")
