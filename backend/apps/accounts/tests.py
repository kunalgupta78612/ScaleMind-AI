"""Tests for JWT authentication, registration, profile, and logout."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AccountsAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("accounts:register")
        self.login_url = reverse("accounts:login")
        self.refresh_url = reverse("accounts:token_refresh")
        self.profile_url = reverse("accounts:profile")
        self.logout_url = reverse("accounts:logout")

    def test_register_assigns_viewer_role(self):
        payload = {
            "username": "alice",
            "email": "alice@example.com",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
            "role": "ADMIN",  # Should be ignored on public registration
        }
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="alice")
        self.assertEqual(user.role, User.Role.VIEWER)

    def test_login_profile_refresh_and_logout(self):
        User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPassword123!",
            role=User.Role.OPERATOR,
        )

        # Unauthenticated profile access fails
        unauth_resp = self.client.get(self.profile_url)
        self.assertEqual(unauth_resp.status_code, status.HTTP_401_UNAUTHORIZED)

        # Login
        login_resp = self.client.post(
            self.login_url,
            {"username": "bob", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_resp.data)
        self.assertIn("refresh", login_resp.data)
        self.assertEqual(login_resp.data["user"]["role"], User.Role.OPERATOR)

        access_token = login_resp.data["access"]
        refresh_token = login_resp.data["refresh"]

        # Profile with JWT
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        profile_resp = self.client.get(self.profile_url)
        self.assertEqual(profile_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(profile_resp.data["username"], "bob")

        # Refresh token
        refresh_resp = self.client.post(
            self.refresh_url,
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(refresh_resp.status_code, status.HTTP_200_OK)
        new_refresh = refresh_resp.data["refresh"]

        # Logout (blacklist new refresh token)
        logout_resp = self.client.post(
            self.logout_url,
            {"refresh": new_refresh},
            format="json",
        )
        self.assertEqual(logout_resp.status_code, status.HTTP_200_OK)

        # Blacklisted refresh token cannot be reused
        reuse_resp = self.client.post(
            self.refresh_url,
            {"refresh": new_refresh},
            format="json",
        )
        self.assertEqual(reuse_resp.status_code, status.HTTP_401_UNAUTHORIZED)
