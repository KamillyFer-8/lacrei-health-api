from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.common.schema import ERROR, VALIDATION_ERROR


class AuthThrottle(AnonRateThrottle):
    scope = "auth"


TOKEN_ERRORS = {400: VALIDATION_ERROR, 401: ERROR, 429: ERROR}
TOKEN_PAIR = inline_serializer(
    "TokenPair", fields={"access": serializers.CharField(), "refresh": serializers.CharField()}
)
REFRESHED_TOKEN = inline_serializer("RefreshedToken", fields={"access": serializers.CharField()})


@extend_schema_view(post=extend_schema(responses={200: TOKEN_PAIR, **TOKEN_ERRORS}))
class TokenView(TokenObtainPairView):
    throttle_classes = [AuthThrottle]


@extend_schema_view(post=extend_schema(responses={200: REFRESHED_TOKEN, **TOKEN_ERRORS}))
class RefreshView(TokenRefreshView):
    throttle_classes = [AuthThrottle]
