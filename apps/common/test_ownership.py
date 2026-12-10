from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db.models import ProtectedError
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from apps.appointments.models import Appointment
from apps.appointments.tests import SCHEDULED_AT
from apps.professionals.models import HealthProfessional
from apps.professionals.tests import PROFESSIONAL

PASSWORD = "fake-ownership-password-2026"
PAYMENT = {
    "value": "100.00",
    "dueDate": "2026-12-15",
    "split": [{"walletId": "wallet_demo", "fixedValue": "30.00"}],
}


class OwnershipTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.owner = users.create_user("owner-example", password=PASSWORD)
        cls.other = users.create_user("other-example", password=PASSWORD)
        cls.professional = HealthProfessional.objects.create(owner=cls.owner, **PROFESSIONAL)
        cls.other_professional = HealthProfessional.objects.create(
            owner=cls.other, **{**PROFESSIONAL, "social_name": "Outra profissional"}
        )
        cls.legacy = HealthProfessional.objects.create(**PROFESSIONAL)
        cls.appointment = cls.schedule(cls.professional)
        cls.other_appointment = cls.schedule(cls.other_professional)
        cls.legacy_appointment = cls.schedule(cls.legacy)

    @staticmethod
    def schedule(professional):
        return Appointment.objects.create(professional=professional, scheduled_at=SCHEDULED_AT)

    def setUp(self):
        cache.clear()
        self.owner_client = self.sign_in(self.owner)
        self.other_client = self.sign_in(self.other)

    def sign_in(self, user):
        client = APIClient()
        response = client.post(
            reverse("token_obtain_pair"),
            {"username": user.username, "password": PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.json()['access']}")
        return client

    def test_each_account_lists_only_its_records(self):
        for client, professional, appointment in (
            (self.owner_client, self.professional, self.appointment),
            (self.other_client, self.other_professional, self.other_appointment),
        ):
            for route, expected in (
                ("healthprofessional-list", professional.pk),
                ("appointment-list", appointment.pk),
            ):
                with self.subTest(route=route, expected=expected):
                    result = client.get(reverse(route))
                    self.assertEqual(result.status_code, 200)
                    self.assertEqual(result.json()["count"], 1)
                    self.assertEqual([item["id"] for item in result.json()["results"]], [expected])

    def test_cross_account_details_and_mutations_match_missing_resources(self):
        for route, foreign_id, payload in (
            ("healthprofessional-detail", self.other_professional.pk, PROFESSIONAL),
            ("appointment-detail", self.other_appointment.pk, {"scheduled_at": SCHEDULED_AT}),
        ):
            foreign = reverse(route, args=[foreign_id])
            missing = reverse(route, args=[999999])
            for method in ("get", "put", "patch", "delete"):
                with self.subTest(route=route, method=method):
                    request = getattr(self.owner_client, method)
                    params = (
                        {"data": payload, "format": "json"} if method in {"put", "patch"} else {}
                    )
                    response = request(foreign, **params)
                    self.assertEqual(response.status_code, 404)
                    self.assertEqual(response.json(), request(missing, **params).json())
        self.other_professional.refresh_from_db()
        self.other_appointment.refresh_from_db()
        self.assertEqual(self.other_professional.social_name, "Outra profissional")
        self.assertEqual(self.other_professional.owner_id, self.other.pk)
        self.assertEqual(self.other_appointment.professional_id, self.other_professional.pk)

    def test_cross_account_appointment_relationship_is_invalid_on_create_and_update(self):
        collection = reverse("appointment-list")
        detail = reverse("appointment-detail", args=[self.appointment.pk])
        error = {"professional": ["Profissional inválido."]}
        for professional_id in (self.other_professional.pk, self.legacy.pk, 999999):
            payload = {"professional": professional_id, "scheduled_at": SCHEDULED_AT}
            for request, url in (
                (self.owner_client.post, collection),
                (self.owner_client.put, detail),
                (self.owner_client.patch, detail),
            ):
                with self.subTest(professional_id=professional_id, method=request.__name__):
                    response = request(url, payload, format="json")
                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(response.json(), error)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.professional_id, self.professional.pk)
        self.assertEqual(Appointment.objects.count(), 3)

    def test_filter_conceals_foreign_legacy_and_missing_professionals(self):
        url = reverse("appointment-list")
        for professional, expected in (
            (self.professional.pk, 1),
            (self.other_professional.pk, 0),
            (self.legacy.pk, 0),
            (999999, 0),
        ):
            with self.subTest(professional=professional):
                response = self.owner_client.get(url, {"professional_id": professional})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["count"], expected)
                if not expected:
                    self.assertEqual(response.json()["results"], [])

    def test_payload_cannot_assign_or_change_professional_owner(self):
        response = self.owner_client.post(
            reverse("healthprofessional-list"),
            {**PROFESSIONAL, "owner": self.other.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("owner", response.json())
        professional = HealthProfessional.objects.get(pk=response.json()["id"])
        self.assertEqual(professional.owner_id, self.owner.pk)
        url = reverse("healthprofessional-detail", args=[professional.pk])
        for method in (self.owner_client.put, self.owner_client.patch):
            response = method(url, {**PROFESSIONAL, "owner": self.other.pk}, format="json")
            self.assertEqual(response.status_code, 200)
            self.assertNotIn("owner", response.json())
            professional.refresh_from_db()
            self.assertEqual(professional.owner_id, self.owner.pk)
        self.assertEqual(self.other_client.get(url).status_code, 404)
        self.assertEqual(self.owner_client.delete(url).status_code, 204)

    def test_owner_can_use_own_appointment_and_mock_payment(self):
        collection = reverse("appointment-list")
        response = self.owner_client.post(
            collection,
            {"professional": self.professional.pk, "scheduled_at": SCHEDULED_AT},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        pk = response.json()["id"]
        detail = reverse("appointment-detail", args=[pk])
        self.assertEqual(self.owner_client.get(detail).status_code, 200)
        self.assertEqual(
            self.owner_client.patch(
                detail, {"scheduled_at": SCHEDULED_AT}, format="json"
            ).status_code,
            200,
        )
        payment = reverse("appointment-payments", args=[pk])
        response = self.owner_client.post(payment, PAYMENT, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertIs(response.json()["simulated"], True)
        self.assertEqual(self.owner_client.delete(detail).status_code, 204)

    def test_payment_cannot_access_foreign_or_unassigned_appointments(self):
        for pk in (self.other_appointment.pk, self.legacy_appointment.pk, 999999):
            response = self.owner_client.post(
                reverse("appointment-payments", args=[pk]), PAYMENT, format="json"
            )
            self.assertEqual(response.status_code, 404)
            self.assertEqual(set(response.json()), {"detail"})

    def test_legacy_details_stay_hidden_and_owner_deletion_is_protected(self):
        for route, pk in (
            ("healthprofessional-detail", self.legacy.pk),
            ("appointment-detail", self.legacy_appointment.pk),
        ):
            for client in (self.owner_client, self.other_client):
                self.assertEqual(client.get(reverse(route, args=[pk])).status_code, 404)
        with self.assertRaises(ProtectedError):
            self.owner.delete()
        self.legacy.refresh_from_db()
        self.assertIsNone(self.legacy.owner_id)
        self.assertEqual(self.legacy_appointment.professional_id, self.legacy.pk)

    def test_staff_and_superuser_have_only_their_own_api_scope(self):
        for index, flags in enumerate(
            ({"is_staff": True}, {"is_staff": True, "is_superuser": True})
        ):
            with self.subTest(flags=flags):
                user = get_user_model().objects.create_user(
                    f"role-{index}", password=PASSWORD, **flags
                )
                client = self.sign_in(user)
                professional = HealthProfessional.objects.create(owner=user, **PROFESSIONAL)
                appointment = self.schedule(professional)
                for collection, detail, owned, foreign in (
                    (
                        "healthprofessional-list",
                        "healthprofessional-detail",
                        professional.pk,
                        self.professional.pk,
                    ),
                    ("appointment-list", "appointment-detail", appointment.pk, self.appointment.pk),
                ):
                    self.assertEqual(client.get(reverse(collection)).json()["count"], 1)
                    self.assertEqual(client.get(reverse(detail, args=[owned])).status_code, 200)
                    self.assertEqual(client.get(reverse(detail, args=[foreign])).status_code, 404)
