from django.db.models import ProtectedError
from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.exceptions import APIException

from apps.common.permissions import IsOwner
from apps.common.schema import ERROR, STANDARD_ERRORS, VALIDATION_ERROR
from apps.professionals.models import HealthProfessional
from apps.professionals.serializers import HealthProfessionalSerializer


class ProfessionalHasAppointments(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "O profissional possui consultas vinculadas."
    default_code = "professional_has_appointments"


PROFESSIONAL_EXAMPLE = OpenApiExample(
    "Profissional fictício",
    value={
        "social_name": "Ágata Exemplo",
        "profession": "Fisioterapeuta",
        "address": "Rua Fictícia, 10",
        "contact": "agata@example.test",
    },
    request_only=True,
)


@extend_schema_view(
    list=extend_schema(responses={200: HealthProfessionalSerializer, **STANDARD_ERRORS}),
    retrieve=extend_schema(
        responses={200: HealthProfessionalSerializer, 404: ERROR, **STANDARD_ERRORS}
    ),
    create=extend_schema(
        examples=[PROFESSIONAL_EXAMPLE],
        responses={201: HealthProfessionalSerializer, 400: VALIDATION_ERROR, **STANDARD_ERRORS},
    ),
    update=extend_schema(
        responses={
            200: HealthProfessionalSerializer,
            400: VALIDATION_ERROR,
            404: ERROR,
            **STANDARD_ERRORS,
        },
    ),
    partial_update=extend_schema(
        responses={
            200: HealthProfessionalSerializer,
            400: VALIDATION_ERROR,
            404: ERROR,
            **STANDARD_ERRORS,
        },
    ),
    destroy=extend_schema(responses={204: None, 404: ERROR, 409: ERROR, **STANDARD_ERRORS}),
)
class HealthProfessionalViewSet(viewsets.ModelViewSet):
    queryset = HealthProfessional.objects.all()
    serializer_class = HealthProfessionalSerializer
    permission_classes = (IsOwner,)

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        return queryset.filter(owner_id=user.pk) if user.is_authenticated else queryset.none()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        try:
            super().perform_destroy(instance)
        except ProtectedError as error:
            raise ProfessionalHasAppointments() from error
