from django.db import models
from rest_framework import serializers

from apps.common.fields import PlainTextField
from apps.professionals.models import HealthProfessional


class HealthProfessionalSerializer(serializers.ModelSerializer):
    serializer_field_mapping = {
        **serializers.ModelSerializer.serializer_field_mapping,
        models.CharField: PlainTextField,
    }

    class Meta:
        model = HealthProfessional
        fields = ("id", "social_name", "profession", "address", "contact")
