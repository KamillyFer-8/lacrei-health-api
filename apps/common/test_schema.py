from django.urls import reverse
from rest_framework.test import APITestCase


class SchemaTests(APITestCase):
    def test_swagger_uses_local_assets_and_schema(self):
        response = self.client.get(reverse("api-docs"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/static/drf_spectacular_sidecar/swagger-ui-dist/")
        self.assertContains(response, reverse("api-schema"))

    def test_schema_describes_bearer_filter_and_payment(self):
        response = self.client.get(reverse("api-schema"), {"format": "json"})
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        self.assertEqual(schema["components"]["securitySchemes"]["jwtAuth"]["scheme"], "bearer")
        paths = schema["paths"]
        parameters = paths["/api/v1/appointments/"]["get"]["parameters"]
        self.assertIn("professional_id", {parameter["name"] for parameter in parameters})
        self.assertIn("503", paths["/api/v1/appointments/{id}/payments/"]["post"]["responses"])
