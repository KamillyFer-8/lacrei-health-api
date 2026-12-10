from rest_framework import serializers

from apps.appointments.models import Appointment
from apps.professionals.models import HealthProfessional


class AppointmentSerializer(serializers.ModelSerializer):
    professional = serializers.PrimaryKeyRelatedField(
        queryset=HealthProfessional.objects.none(),
        error_messages={"does_not_exist": "Profissional inválido."},
    )

    class Meta:
        model = Appointment
        fields = ("id", "scheduled_at", "professional")

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        if request is not None and request.user.is_authenticated:
            fields["professional"].queryset = HealthProfessional.objects.filter(
                owner_id=request.user.pk
            )
        return fields
