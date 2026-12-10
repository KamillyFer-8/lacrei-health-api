from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.appointments.models import Appointment
from apps.payments.services import AsaasMock, GatewayUnavailable
from apps.professionals.models import HealthProfessional
from apps.professionals.tests import PROFESSIONAL


class PaymentTests(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("payment-test")
        self.client.force_authenticate(user)
        professional = HealthProfessional.objects.create(owner=user, **PROFESSIONAL)
        self.appointment = Appointment.objects.create(
            professional=professional, scheduled_at=datetime(2026, 12, 8, 14, tzinfo=UTC)
        )
        self.url = reverse("appointment-payments", args=[self.appointment.pk])
        self.payload = {
            "value": "100.00",
            "dueDate": "2026-12-08",
            "split": [{"walletId": "wallet_demo", "fixedValue": "30.00"}],
        }

    def test_creates_mock_payment_and_passes_asaas_shape(self):
        with patch.object(AsaasMock, "create_payment", wraps=AsaasMock().create_payment) as mock:
            response = self.client.post(self.url, self.payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["simulated"])
        self.assertEqual(response.json()["status"], "PENDING")
        self.assertEqual(response.json()["split"], self.payload["split"])
        args = mock.call_args.args[0]
        self.assertEqual(args["value"], Decimal("100.00"))
        self.assertEqual(args["customer"], "cus_mock_demo")
        self.assertEqual(args["billingType"], "UNDEFINED")
        self.assertEqual(args["dueDate"], "2026-12-08")

    def test_rejects_invalid_value_or_split(self):
        invalid_changes = (
            {"value": "-1"},
            {"dueDate": "2026-02-30"},
            {"split": []},
            {"split": self.payload["split"] * 2},
            {"split": [{"walletId": "wallet_demo", "fixedValue": "100.01"}]},
        )
        for changes in invalid_changes:
            with self.subTest(changes=changes):
                response = self.client.post(self.url, {**self.payload, **changes}, format="json")
                self.assertEqual(response.status_code, 400)

    def test_requires_existing_appointment(self):
        url = reverse("appointment-payments", args=[self.appointment.pk + 1])
        self.assertEqual(self.client.post(url, self.payload, format="json").status_code, 404)

    def test_gateway_failure_omits_internal_details(self):
        with patch.object(AsaasMock, "create_payment", side_effect=GatewayUnavailable("private")):
            response = self.client.post(self.url, self.payload, format="json")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("private", response.json()["detail"])
