from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.professionals.models import HealthProfessional

PROFESSIONAL = {
    "social_name": "Ágata Exemplo",
    "profession": "Fisioterapeuta",
    "address": "Rua Fictícia, 10",
    "contact": "agata@example.test",
}


class ProfessionalTests(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("professional-test")
        self.client.force_authenticate(user)
        self.list_url = reverse("healthprofessional-list")
        self.professional = HealthProfessional.objects.create(owner=user, **PROFESSIONAL)
        self.detail_url = reverse("healthprofessional-detail", args=[self.professional.pk])

    def test_create_preserves_accents_and_trims(self):
        response = self.client.post(
            self.list_url, {**PROFESSIONAL, "social_name": "  Ágata Exemplo  "}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["social_name"], "Ágata Exemplo")

    def test_create_validates_required_fields_and_text(self):
        cases = ({}, {**PROFESSIONAL, "contact": 123}, {**PROFESSIONAL, "contact": "\nabc"})
        for payload in cases:
            with self.subTest(payload=payload):
                response = self.client.post(self.list_url, payload, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertIn("contact", response.json())

    def test_list_and_retrieve(self):
        response = self.client.get(self.list_url, HTTP_ACCEPT="application/json")
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["results"][0]["id"], self.professional.pk)
        self.assertEqual(self.client.get(self.detail_url).json()["profession"], "Fisioterapeuta")

    def test_put_and_patch(self):
        response = self.client.put(
            self.detail_url, {**PROFESSIONAL, "profession": "Nutricionista"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        response = self.client.patch(
            self.detail_url, {"contact": "novo@example.test"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.professional.refresh_from_db()
        self.assertEqual(self.professional.contact, "novo@example.test")
        self.assertEqual(self.professional.profession, "Nutricionista")

    def test_delete_and_missing(self):
        self.assertEqual(self.client.delete(self.detail_url).status_code, 204)
        self.assertEqual(self.client.get(self.detail_url).status_code, 404)
