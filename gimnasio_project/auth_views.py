from uuid import UUID

from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import RefreshToken

from .models import ApiSession


class ApiTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        api_session = ApiSession.objects.create(
            user=user,
            expires_at=timezone.now() + api_settings.REFRESH_TOKEN_LIFETIME,
        )
        token["sid"] = str(api_session.pk)
        return token


class ApiTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        try:
            refresh = RefreshToken(attrs["refresh"])
            api_session = ApiSession.objects.get(
                pk=UUID(str(refresh["sid"])),
                user_id=refresh["user_id"],
            )
        except (ApiSession.DoesNotExist, KeyError, TokenError, ValueError):
            raise AuthenticationFailed("El refresh no es válido o fue revocado.")

        if not api_session.is_active:
            raise AuthenticationFailed("La sesión de API fue revocada o expiró.")

        return super().validate(attrs)


@api_view(["POST"])
@permission_classes([AllowAny])
def api_logout(request):
    refresh_value = request.data.get("refresh")
    if not refresh_value:
        return Response(
            {"detail": "Debes proporcionar el refresh token."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        refresh = RefreshToken(refresh_value)
        api_session = ApiSession.objects.get(
            pk=UUID(str(refresh["sid"])),
            user_id=refresh["user_id"],
        )
    except (ApiSession.DoesNotExist, KeyError, TokenError, ValueError):
        raise AuthenticationFailed("El refresh no es válido o fue revocado.")

    with transaction.atomic():
        api_session.revoked_at = timezone.now()
        api_session.save(update_fields=["revoked_at"])
        refresh.blacklist()

    return Response(
        {"detail": "Sesión de API cerrada correctamente."},
        status=status.HTTP_200_OK,
    )
