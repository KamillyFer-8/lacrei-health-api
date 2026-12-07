from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import SimpleRouter

from apps.appointments.views import AppointmentViewSet
from apps.common.auth import RefreshView, TokenView
from apps.common.health import health
from apps.payments.views import AppointmentPaymentView
from apps.professionals.views import HealthProfessionalViewSet

router = SimpleRouter()
router.register("professionals", HealthProfessionalViewSet)
router.register("appointments", AppointmentViewSet)

urlpatterns = [
    path("health/", health, name="health"),
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/v1/auth/token/", TokenView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/token/refresh/", RefreshView.as_view(), name="token_refresh"),
    path(
        "api/v1/appointments/<int:pk>/payments/",
        AppointmentPaymentView.as_view(),
        name="appointment-payments",
    ),
    path("api/v1/", include(router.urls)),
]
