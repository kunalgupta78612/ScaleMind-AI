"""Non-database unit tests for accounts URLs, serializers, and RBAC permissions."""

import os
import unittest
from types import SimpleNamespace

import django
from django.test import RequestFactory
from django.urls import resolve, reverse

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
django.setup()

from apps.accounts.models import User  # noqa: E402
from apps.accounts.serializers import RegisterSerializer, UserProfileSerializer  # noqa: E402
from apps.accounts.views import LoginView, LogoutView, ProfileView, RegisterView  # noqa: E402
from apps.core.permissions import IsAdmin, IsAdminOrOperator, IsAdminOrOperatorOrReadOnly  # noqa: E402


class AccountsNonDBTests(unittest.TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_auth_urls_resolve_to_expected_views(self):
        self.assertEqual(resolve(reverse("accounts:register")).func.view_class, RegisterView)
        self.assertEqual(resolve(reverse("accounts:login")).func.view_class, LoginView)
        self.assertEqual(resolve(reverse("accounts:profile")).func.view_class, ProfileView)
        self.assertEqual(resolve(reverse("accounts:logout")).func.view_class, LogoutView)
        self.assertEqual(reverse("accounts:token_refresh"), "/api/v1/auth/token/refresh/")

    def test_register_serializer_rejects_mismatched_passwords(self):
        serializer = RegisterSerializer()
        with self.assertRaises(Exception) as ctx:
            serializer.validate(
                {
                    "password": "StrongPassword123!",
                    "password_confirm": "DifferentPassword123!",
                }
            )
        self.assertIn("password_confirm", str(ctx.exception))

    def test_user_profile_serializer_protects_role_and_status(self):
        read_only = set(UserProfileSerializer.Meta.read_only_fields)
        self.assertTrue({"id", "username", "role", "is_active"}.issubset(read_only))

    def test_rbac_permissions_enforce_roles(self):
        viewer = SimpleNamespace(is_authenticated=True, is_superuser=False, role=User.Role.VIEWER)
        operator = SimpleNamespace(is_authenticated=True, is_superuser=False, role=User.Role.OPERATOR)
        admin = SimpleNamespace(is_authenticated=True, is_superuser=False, role=User.Role.ADMIN)
        anon = SimpleNamespace(is_authenticated=False, is_superuser=False, role=None)

        get_req = self.factory.get("/")
        post_req = self.factory.post("/")

        for req, user, expected in [
            (get_req, anon, False),
            (get_req, viewer, True),
            (post_req, viewer, False),
            (post_req, operator, True),
            (post_req, admin, True),
        ]:
            req.user = user
            self.assertEqual(IsAdminOrOperatorOrReadOnly().has_permission(req, None), expected)

        post_req.user = viewer
        self.assertFalse(IsAdminOrOperator().has_permission(post_req, None))
        self.assertFalse(IsAdmin().has_permission(post_req, None))

        post_req.user = operator
        self.assertTrue(IsAdminOrOperator().has_permission(post_req, None))
        self.assertFalse(IsAdmin().has_permission(post_req, None))

        post_req.user = admin
        self.assertTrue(IsAdmin().has_permission(post_req, None))


if __name__ == "__main__":
    unittest.main()
