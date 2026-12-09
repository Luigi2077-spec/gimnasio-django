from uuid import UUID

from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import ApiSession


class ApiSessionJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        result = super().authenticate(request)
        if result is None:
            return None

        user, token = result
        session_id = token.get("sid")
        try:
            session_id = UUID(str(session_id))
        except (TypeError, ValueError, AttributeError):
            raise AuthenticationFailed("El token no pertenece a una sesión de API válida.")

        api_session = ApiSession.objects.filter(
            pk=session_id,
            user=user,
        ).first()
        if api_session is None or not api_session.is_active:
            raise AuthenticationFailed("La sesión de API fue revocada o expiró.")

        return result
