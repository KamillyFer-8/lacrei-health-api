from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import APIException
from rest_framework.response import Response

from apps.appointments.models import Appointment
from apps.common.schema import ERROR, STANDARD_ERRORS, VALIDATION_ERROR
from apps.payments.serializers import PaymentRequestSerializer, PaymentResponseSerializer
from apps.payments.services import GatewayUnavailable, create_appointment_payment


class PaymentUnavailable(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "O serviço de demonstração de cobrança está indisponível."
    default_code = "payment_gateway_unavailable"


class AppointmentPaymentView(generics.GenericAPIView):
    queryset = Appointment.objects.all()
    serializer_class = PaymentRequestSerializer

    @extend_schema(
        examples=[
            OpenApiExample(
                "Split fictício",
                value={
                    "value": "100.00",
                    "dueDate": "2026-12-08",
                    "split": [{"walletId": "wallet_demo", "fixedValue": "30.00"}],
                },
                request_only=True,
            ),
        ],
        responses={
            201: PaymentResponseSerializer,
            400: VALIDATION_ERROR,
            404: ERROR,
            503: ERROR,
            **STANDARD_ERRORS,
        },
    )
    def post(self, request, *args, **kwargs):
        appointment = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = create_appointment_payment(appointment.pk, serializer.validated_data)
        except GatewayUnavailable as error:
            raise PaymentUnavailable() from error
        return Response(PaymentResponseSerializer(result).data, status=status.HTTP_201_CREATED)
