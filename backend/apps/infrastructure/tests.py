"""Tests for ServerNode and ManagedApplication CRUD and role permissions."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import ManagedApplication, ServerNode

User = get_user_model()


class InfrastructureAPITests(APITestCase):
    def setUp(self):
        self.viewer = User.objects.create_user(
            username="viewer_user",
            email="viewer@example.com",
            password="StrongPassword123!",
            role=User.Role.VIEWER,
        )
        self.operator = User.objects.create_user(
            username="operator_user",
            email="operator@example.com",
            password="StrongPassword123!",
            role=User.Role.OPERATOR,
        )
        self.servers_url = reverse("infrastructure:servernode-list")
        self.apps_url = reverse("infrastructure:managedapplication-list")

        self.server = ServerNode.objects.create(
            name="swarm-manager-01",
            host_ip="10.0.1.10",
            prometheus_instance="node-exporter:9100",
            cpu_cores=4,
            total_ram_mb=8192,
        )

    def test_viewer_has_read_only_access(self):
        self.client.force_authenticate(user=self.viewer)

        list_resp = self.client.get(self.servers_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)

        create_resp = self.client.post(
            self.servers_url,
            {
                "name": "worker-02",
                "host_ip": "10.0.1.11",
                "prometheus_instance": "10.0.1.11:9100",
                "cpu_cores": 2,
                "total_ram_mb": 4096,
            },
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_operator_server_node_crud(self):
        self.client.force_authenticate(user=self.operator)

        # Create
        create_resp = self.client.post(
            self.servers_url,
            {
                "name": "worker-01",
                "host_ip": "10.0.1.12",
                "prometheus_instance": "10.0.1.12:9100",
                "cpu_cores": 8,
                "total_ram_mb": 16384,
            },
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        node_id = create_resp.data["id"]

        # Retrieve
        detail_url = reverse("infrastructure:servernode-detail", args=[node_id])
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)

        # Update
        patch_resp = self.client.patch(detail_url, {"status": "DEGRADED"}, format="json")
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["status"], "DEGRADED")

        # Delete
        self.assertEqual(self.client.delete(detail_url).status_code, status.HTTP_204_NO_CONTENT)

    def test_operator_managed_application_crud_and_validation(self):
        self.client.force_authenticate(user=self.operator)

        # Invalid swarm_service_name rejected
        bad_resp = self.client.post(
            self.apps_url,
            {
                "name": "Bad App",
                "swarm_service_name": "invalid service name!",
                "server_node": self.server.id,
            },
            format="json",
        )
        self.assertEqual(bad_resp.status_code, status.HTTP_400_BAD_REQUEST)

        # Create valid application
        create_resp = self.client.post(
            self.apps_url,
            {
                "name": "Demo Web",
                "swarm_service_name": "demo_web",
                "server_node": self.server.id,
                "health_check_url": "http://localhost:8001/health",
                "current_replicas": 2,
                "desired_replicas": 2,
            },
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        app_id = create_resp.data["id"]

        # Protected delete on ServerNode while app exists
        server_detail = reverse("infrastructure:servernode-detail", args=[self.server.id])
        self.assertEqual(self.client.delete(server_detail).status_code, status.HTTP_409_CONFLICT)

        # Update & delete application
        app_detail = reverse("infrastructure:managedapplication-detail", args=[app_id])
        patch_resp = self.client.patch(app_detail, {"desired_replicas": 3}, format="json")
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["desired_replicas"], 3)

        self.assertEqual(self.client.delete(app_detail).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(ManagedApplication.objects.count(), 0)
