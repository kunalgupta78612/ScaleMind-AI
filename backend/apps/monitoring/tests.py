"""Database-backed API tests for CPU & RAM metric ingestion and retrieval."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.applications.services import assign_new_api_key
from apps.infrastructure.models import ManagedApplication

from .models import ApiTrafficMetric, ApplicationMetric

User = get_user_model()


class MonitoringAPITests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="mon_owner",
            email="monowner@example.com",
            password="StrongPassword123!",
            role=User.Role.OPERATOR,
        )
        self.other = User.objects.create_user(
            username="mon_other",
            email="monother@example.com",
            password="StrongPassword123!",
            role=User.Role.VIEWER,
        )
        self.app = ManagedApplication.objects.create(
            name="Monitored App",
            app_type=ManagedApplication.AppType.DJANGO,
            owner=self.owner,
        )
        self.raw_key = assign_new_api_key(self.app, save=True)
        self.ingest_url = reverse("monitoring:metric-list-create")
        self.latest_url = reverse("monitoring:metric-latest")
        self.history_url = reverse("monitoring:metric-history")

    def test_ingest_requires_valid_active_api_key(self):
        payload = {
            "metric_scope": "APPLICATION",
            "cpu_percent": 42.5,
            "ram_used_mb": 512.0,
            "ram_percent": 12.5,
            "ram_total_mb": 4096.0,
            "ram_available_mb": 3584.0,
        }

        # Invalid key rejected
        bad_resp = self.client.post(
            self.ingest_url,
            payload,
            format="json",
            HTTP_X_APPLICATION_ID=str(self.app.app_id),
            HTTP_X_API_KEY="sm_invalid.key",
        )
        self.assertEqual(bad_resp.status_code, status.HTTP_401_UNAUTHORIZED)

        # Valid key accepted
        ok_resp = self.client.post(
            self.ingest_url,
            payload,
            format="json",
            HTTP_X_APPLICATION_ID=str(self.app.app_id),
            HTTP_X_API_KEY=self.raw_key,
        )
        self.assertEqual(ok_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ApplicationMetric.objects.count(), 1)

        # Inactive app rejected
        self.app.is_active = False
        self.app.save(update_fields=["is_active"])
        inactive_resp = self.client.post(
            self.ingest_url,
            payload,
            format="json",
            HTTP_X_APPLICATION_ID=str(self.app.app_id),
            HTTP_X_API_KEY=self.raw_key,
        )
        self.assertEqual(inactive_resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_retrieval_enforces_ownership(self):
        ApplicationMetric.objects.create(
            application=self.app,
            metric_scope="HOST",
            cpu_percent=30.0,
            ram_used_mb=2048.0,
            ram_percent=25.0,
            ram_total_mb=8192.0,
            ram_available_mb=6144.0,
        )

        # Other user cannot access owner's latest/history
        self.client.force_authenticate(user=self.other)
        self.assertEqual(
            self.client.get(f"{self.latest_url}?application={self.app.id}").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Owner can retrieve latest and history
        self.client.force_authenticate(user=self.owner)
        latest_resp = self.client.get(f"{self.latest_url}?application={self.app.id}")
        self.assertEqual(latest_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(latest_resp.data["latest"]["cpu_percent"], 30.0)

        history_resp = self.client.get(f"{self.history_url}?application={self.app.id}")
        self.assertEqual(history_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(history_resp.data["count"], 1)

    def test_traffic_batch_ingest_and_summary(self):
        traffic_url = reverse("monitoring:traffic-list-create")
        summary_url = reverse("monitoring:traffic-summary")

        resp = self.client.post(
            traffic_url,
            {
                "metrics": [
                    {
                        "http_method": "GET",
                        "endpoint": "/api/work",
                        "total_requests": 4,
                        "success_2xx": 3,
                        "error_4xx": 1,
                        "error_5xx": 0,
                        "avg_response_time_ms": 25.0,
                        "min_response_time_ms": 10.0,
                        "max_response_time_ms": 50.0,
                    }
                ]
            },
            format="json",
            HTTP_X_APPLICATION_ID=str(self.app.app_id),
            HTTP_X_API_KEY=self.raw_key,
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ApiTrafficMetric.objects.count(), 1)

        self.client.force_authenticate(user=self.owner)
        summary_resp = self.client.get(f"{summary_url}?application={self.app.id}")
        self.assertEqual(summary_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(summary_resp.data["totals"]["total_requests"], 4)
        self.assertEqual(summary_resp.data["totals"]["failed_requests"], 1)
        self.assertEqual(len(summary_resp.data["endpoints"]), 1)
