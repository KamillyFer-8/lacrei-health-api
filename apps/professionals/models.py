from django.conf import settings
from django.db import models


class HealthProfessional(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True)
    social_name = models.CharField(max_length=150)
    profession = models.CharField(max_length=120)
    address = models.CharField(max_length=255)
    contact = models.CharField(max_length=150)

    class Meta:
        ordering = ("id",)
