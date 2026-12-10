from apps.appointments.models import Appointment
from apps.common.permissions import IsOwner


class OwnedAppointmentMixin:
    queryset = Appointment.objects.select_related("professional")
    permission_classes = (IsOwner,)

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_authenticated:
            return queryset.filter(professional__owner_id=user.pk)
        return queryset.none()
