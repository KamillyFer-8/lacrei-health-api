from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from apps.professionals.models import HealthProfessional
from apps.professionals.tests import PROFESSIONAL


class SecurityTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.password = "fake-Local-Test-Password-2026"
        self.user = get_user_model().objects.create_user("operator", password=self.password)
        self.list_url = reverse("healthprofessional-list")

    def test_missing_invalid_and_expired_tokens(self):
        expired = AccessToken.for_user(self.user)
        expired.set_exp(lifetime=timedelta(minutes=-1))
        for authorization in ("", "Bearer invalid", f"Bearer {expired}"):
            with self.subTest(authorization=bool(authorization)):
                response = self.client.get(self.list_url, HTTP_AUTHORIZATION=authorization)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response["Content-Type"], "application/json")

    def test_token_issue_refresh_and_authorized_request(self):
        response = self.client.post(
            reverse("token_obtain_pair"),
            {"username": self.user.username, "password": self.password},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        refresh = self.client.post(
            reverse("token_refresh"), {"refresh": response.json()["refresh"]}, format="json"
        )
        self.assertEqual(refresh.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.json()['access']}")
        self.assertEqual(self.client.get(self.list_url).status_code, 200)

    def test_invalid_credentials_do_not_issue_a_token(self):
        response = self.client.post(
            reverse("token_obtain_pair"),
            {"username": self.user.username, "password": "incorrect-test-password"},
            format="json",
        )
        self.assertEqual(response.status_code, 401)
        self.assertNotIn("access", response.json())
        self.assertNotIn("refresh", response.json())

    @override_settings(CORS_ALLOWED_ORIGINS=["https://client.example.test"])
    def test_cors_preflight_allowlist(self):
        for origin, expected in (
            ("https://client.example.test", "https://client.example.test"),
            ("https://other.example.test", None),
        ):
            response = self.client.options(
                self.list_url, HTTP_ORIGIN=origin, HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST"
            )
            self.assertEqual(response.get("Access-Control-Allow-Origin"), expected)

    def test_orm_preserves_input_and_access_log_omits_sensitive_values(self):
        self.client.force_authenticate(self.user)
        payload = {**PROFESSIONAL, "social_name": "D'Ávila; SELECT"}
        marker = "private-query-value"
        with self.assertLogs("lacrei.http", level="INFO") as records:
            response = self.client.post(f"{self.list_url}?private={marker}", payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(HealthProfessional.objects.get().social_name, payload["social_name"])
        output = "\n".join(records.output)
        self.assertIn("route=healthprofessional-list status=201", output)
        for value in (*payload.values(), marker, self.password):
            self.assertNotIn(value, output)

    def test_unmatched_api_path_is_json(self):
        response = self.client.get("/api/v1/missing/")
        self.assertEqual(response.status_code, 404)
        self.assertIn("detail", response.json())
