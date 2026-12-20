"""Non-database unit tests for API key generation, hashing, verification, permissions, and URLs."""

import os
import unittest
from types import SimpleNamespace

import django
from django.test import RequestFactory
from django.urls import resolve, reverse

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
django.setup()

from apps.applications.permissions import IsApplicationOwnerOrAdmin  # noqa: E402
from apps.applications.serializers import ApplicationCreateSerializer, ApplicationSerializer  # noqa: E402
from apps.applications.services import assign_new_api_key, generate_api_key, hash_api_key, verify_api_key  # noqa: E402


class ApplicationsNonDBTests(unittest.TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_generate_api_key_uniqueness_and_format(self):
        k1 = generate_api_key()
        k2 = generate_api_key()
        self.assertNotEqual(k1.raw_key, k2.raw_key)
        self.assertNotEqual(k1.key_hash, k2.key_hash)
        self.assertTrue(k1.raw_key.startswith("sm_"))
        self.assertTrue(k1.raw_key.startswith(f"{k1.prefix}."))
        self.assertEqual(k1.key_hash, hash_api_key(k1.raw_key))
        self.assertNotIn(k1.raw_key, k1.key_hash)

    def test_verify_api_key_handles_valid_invalid_and_inactive(self):
        app = SimpleNamespace(
            api_key_prefix="",
            api_key_hash="",
            api_key_created_at=None,
            is_active=True,
        )
        raw_key = assign_new_api_key(app, save=False)

        self.assertTrue(verify_api_key(app, raw_key))
        self.assertFalse(verify_api_key(app, f"{raw_key}tampered"))
        self.assertFalse(verify_api_key(app, ""))

        app.is_active = False
        self.assertFalse(verify_api_key(app, raw_key))

    def test_serializers_never_expose_api_key_hash(self):
        self.assertNotIn("api_key_hash", ApplicationSerializer.Meta.fields)
        self.assertNotIn("api_key_hash", ApplicationCreateSerializer.Meta.fields)
        self.assertNotIn("api_key", ApplicationSerializer.Meta.fields)
        self.assertIn("api_key", ApplicationCreateSerializer.Meta.fields)

    def test_owner_or_admin_permission(self):
        perm = IsApplicationOwnerOrAdmin()
        owner = SimpleNamespace(id=1, is_authenticated=True, is_superuser=False, role="VIEWER")
        other = SimpleNamespace(id=2, is_authenticated=True, is_superuser=False, role="OPERATOR")
        admin = SimpleNamespace(id=3, is_authenticated=True, is_superuser=False, role="ADMIN")
        app_obj = SimpleNamespace(owner_id=1)

        req = self.factory.get("/")
        req.user = owner
        self.assertTrue(perm.has_object_permission(req, None, app_obj))

        req.user = other
        self.assertFalse(perm.has_object_permission(req, None, app_obj))

        req.user = admin
        self.assertTrue(perm.has_object_permission(req, None, app_obj))

    def test_application_urls_resolve(self):
        self.assertEqual(reverse("applications:application-list"), "/api/v1/applications/")
        self.assertEqual(reverse("applications:application-detail", args=[1]), "/api/v1/applications/1/")
        self.assertEqual(
            reverse("applications:application-regenerate-key", args=[1]),
            "/api/v1/applications/1/regenerate-key/",
        )
        match = resolve("/api/v1/applications/1/regenerate-key/")
        self.assertEqual(match.url_name, "application-regenerate-key")


if __name__ == "__main__":
    unittest.main()
