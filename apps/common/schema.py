from drf_spectacular.utils import OpenApiExample, OpenApiResponse, inline_serializer
from rest_framework import serializers

ERROR = inline_serializer("ApiError", fields={"detail": serializers.CharField()})
VALIDATION_ERROR = OpenApiResponse(
    description="Erros de validação por campo.",
    response={"type": "object", "additionalProperties": {}},
    examples=[
        OpenApiExample("Campo ausente", value={"social_name": ["Este campo é obrigatório."]})
    ],
)
STANDARD_ERRORS = {401: ERROR, 403: ERROR, 429: ERROR, 500: ERROR}
