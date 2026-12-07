from django.db import models


class HealthProfessional(models.Model):
    social_name = models.CharField(max_length=150)
    profession = models.CharField(max_length=120)
    address = models.CharField(max_length=255)
    contact = models.CharField(max_length=150)

    class Meta:
        ordering = ("id",)
