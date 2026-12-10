from django.db import models

from apps.professionals.models import HealthProfessional


class Appointment(models.Model):
    scheduled_at = models.DateTimeField()
    professional = models.ForeignKey(
        HealthProfessional, on_delete=models.PROTECT, related_name="appointments"
    )

    class Meta:
        ordering = ("id",)

    @property
    def owner_id(self):
        return self.professional.owner_id
