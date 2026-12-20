"""Database-backed API tests for application management and API key lifecycle."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.infrastructure.models import ManagedApplication

from .services import verify_api_key

User = get_user_model()


class ApplicationsAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="owner_a",
            email="ownera@example.com",
            password="StrongPassword123!",
            role=User.Role.VIEWER,
        )
        self.user_b = User.objects.create_user(
            username="owner_b",
            email="ownerb@example.com",
            password="StrongPassword123!",
            role=User.Role.OPERATOR,
        )
        self.admin = User.objects.create_user(
            username="admin_user",
            email="admin@example.com",
            password="StrongPassword123!",
            role=User.Role.ADMIN,
        )
        self.list_url = reverse("applications:application-list")

    def test_create_application_generates_uuid_and_one_time_api_key(self):
        self.client.force_authenticate(user=self.user_a)
        resp = self.client.post(
            self.list_url,
            {
                "name": "Orders API",
                "description": "FastAPI microservice",
                "app_type": "FASTAPI",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertIn("app_id", resp.data)
        self.assertIn("api_key", resp.data)
        self.assertNotIn("api_key_hash", resp.data)

        app = ManagedApplication.objects.get(id=resp.data["id"])
        self.assertEqual(app.owner, self.user_a)
        self.assertTrue(verify_api_key(app, resp.data["api_key"]))

        # Listing never exposes raw api_key or api_key_hash
        list_resp = self.client.get(self.list_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        item = list_resp.data["results"][0]
        self.assertNotIn("api_key", item)
        self.assertNotIn("api_key_hash", item)

    def test_ownership_isolation_and_admin_access(self):
        self.client.force_authenticate(user=self.user_a)
        create_resp = self.client.post(
            self.list_url,
            {"name": "User A App", "app_type": "DJANGO"},
            format="json",
        )
        app_id = create_resp.data["id"]
        detail_url = reverse("applications:application-detail", args=[app_id])

        # User B cannot access User A's app
        self.client.force_authenticate(user=self.user_b)
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_404_NOT_FOUND)

        # Admin can access User A's app
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)

    def test_regenerate_key_invalidates_old_key(self):
        self.client.force_authenticate(user=self.user_a)
        create_resp = self.client.post(
            self.list_url,
            {"name": "Billing App", "app_type": "FLASK"},
            format="json",
        )
        app_id = create_resp.data["id"]
        old_key = create_resp.data["api_key"]

        regen_url = reverse("applications:application-regenerate-key", args=[app_id])
        regen_resp = self.client.post(regen_url)
        self.assertEqual(regen_resp.status_code, status.HTTP_200_OK)
        new_key = regen_resp.data["api_key"]
        self.assertNotEqual(old_key, new_key)

        app = ManagedApplication.objects.get(id=app_id)
        self.assertFalse(verify_api_key(app, old_key))
        self.assertTrue(verify_api_key(app, new_key))
