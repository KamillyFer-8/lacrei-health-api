from datetime import UTC, datetime

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.appointments.models import Appointment
from apps.professionals.models import HealthProfessional
from apps.professionals.tests import PROFESSIONAL

SCHEDULED_AT = "2026-12-08T14:00:00Z"


class AppointmentTests(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("appointment-test")
        self.client.force_authenticate(user)
        self.professional = HealthProfessional.objects.create(owner=user, **PROFESSIONAL)
        self.other = HealthProfessional.objects.create(owner=user, **PROFESSIONAL)
        self.appointment = Appointment.objects.create(
            professional=self.professional, scheduled_at=datetime(2026, 12, 8, 14, tzinfo=UTC)
        )
        self.list_url = reverse("appointment-list")
        self.detail_url = reverse("appointment-detail", args=[self.appointment.pk])
        self.payload = {"professional": self.professional.pk, "scheduled_at": SCHEDULED_AT}

    def test_create_and_retrieve(self):
        response = self.client.post(self.list_url, self.payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["scheduled_at"], SCHEDULED_AT)
        result = self.client.get(self.detail_url).json()
        self.assertEqual(result["professional"], self.professional.pk)

    def test_create_errors(self):
        cases = (
            ({}, {"scheduled_at", "professional"}),
            ({**self.payload, "scheduled_at": "2026-02-30"}, {"scheduled_at"}),
            ({**self.payload, "professional": self.other.pk + 1}, {"professional"}),
        )
        for payload, errors in cases:
            with self.subTest(payload=payload):
                response = self.client.post(self.list_url, payload, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertEqual(set(response.json()), errors)

    def test_list_filter_and_empty_results(self):
        self.assertEqual(self.client.get(self.list_url).json()["count"], 1)
        response = self.client.get(self.list_url, {"professional_id": self.professional.pk})
        self.assertEqual(response.json()["results"][0]["id"], self.appointment.pk)
        response = self.client.get(self.list_url, {"professional_id": self.other.pk})
        self.assertEqual(response.json()["results"], [])

    def test_list_rejects_invalid_filters(self):
        for query in ("0", "-1", "texto", "", "9223372036854775808", "1&professional_id=2"):
            with self.subTest(query=query):
                response = self.client.get(f"{self.list_url}?professional_id={query}")
                self.assertEqual(response.status_code, 400)

    def test_put_patch_delete_and_missing(self):
        response = self.client.put(
            self.detail_url, {**self.payload, "professional": self.other.pk}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        response = self.client.patch(
            self.detail_url, {"scheduled_at": "2026-12-09T14:00:00Z"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["professional"], self.other.pk)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 204)
        self.assertEqual(self.client.get(self.detail_url).status_code, 404)

    def test_professional_with_appointments_cannot_be_deleted(self):
        url = reverse("healthprofessional-detail", args=[self.professional.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 409)
        self.assertIn("detail", response.json())
        self.assertTrue(Appointment.objects.filter(pk=self.appointment.pk).exists())
