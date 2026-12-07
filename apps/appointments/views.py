from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    extend_schema,
    extend_schema_view,
)
from rest_framework import serializers, viewsets

from apps.appointments.models import Appointment
from apps.appointments.serializers import AppointmentSerializer
from apps.common.schema import ERROR, STANDARD_ERRORS, VALIDATION_ERROR


class ProfessionalFilter(serializers.Serializer):
    professional_id = serializers.RegexField(
        r"\A[0-9]{1,19}\Z",
        required=False,
        trim_whitespace=False,
    )

    def validate_professional_id(self, value):
        number = int(value)
        if not 1 <= number <= 2**63 - 1:
            raise serializers.ValidationError("Informe um identificador positivo válido.")
        return number


APPOINTMENT_WRITE = {
    200: AppointmentSerializer,
    400: VALIDATION_ERROR,
    404: ERROR,
    **STANDARD_ERRORS,
}


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter("professional_id", int, description="ID positivo do profissional."),
        ],
        responses={200: AppointmentSerializer, 400: VALIDATION_ERROR, **STANDARD_ERRORS},
    ),
    retrieve=extend_schema(responses={200: AppointmentSerializer, 404: ERROR, **STANDARD_ERRORS}),
    create=extend_schema(
        examples=[
            OpenApiExample(
                "Consulta fictícia",
                value={"professional": 1, "scheduled_at": "2026-12-08T14:00:00Z"},
                request_only=True,
            ),
        ],
        responses={201: AppointmentSerializer, 400: VALIDATION_ERROR, **STANDARD_ERRORS},
    ),
    update=extend_schema(responses=APPOINTMENT_WRITE),
    partial_update=extend_schema(responses=APPOINTMENT_WRITE),
    destroy=extend_schema(responses={204: None, 404: ERROR, **STANDARD_ERRORS}),
)
class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if self.action != "list":
            return queryset

        params = self.request.query_params
        if len(params.getlist("professional_id")) > 1:
            raise serializers.ValidationError(
                {"professional_id": ["Informe um único identificador."]}
            )
        filters = ProfessionalFilter(data=params.dict())
        filters.is_valid(raise_exception=True)
        if professional_id := filters.validated_data.get("professional_id"):
            return queryset.filter(professional_id=professional_id)
        return queryset
