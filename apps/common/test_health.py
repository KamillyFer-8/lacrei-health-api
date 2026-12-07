from unittest.mock import patch

from django.db import OperationalError
from django.urls import reverse
from rest_framework.test import APITestCase


class HealthTests(APITestCase):
    def test_checks_postgresql(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_reports_unavailable_without_database_error_details(self):
        with patch("apps.common.health.connection.cursor", side_effect=OperationalError("private")):
            response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})
