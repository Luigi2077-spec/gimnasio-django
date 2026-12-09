from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from .models import ApiSession


class PruebasLoginWeb(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            username="tester",
            password="clave-segura-123",
        )

    def test_vistas_web_redirigen_sin_sesion(self):
        urls = [
            "/",
            "/planes/",
            "/planes/crear/",
            "/planes/editar/1/",
            "/planes/eliminar/1/",
            "/socios/",
            "/socios/crear/",
            "/socios/editar/1/",
            "/socios/eliminar/1/",
        ]
        for url in urls:
            with self.subTest(url=url):
                respuesta = self.client.get(url)
                self.assertEqual(respuesta.status_code, 302)
                self.assertIn("/login/", respuesta.url)

    def test_sesion_web_permite_acceso_y_emite_cookie_persistente(self):
        respuesta_login = self.client.post(
            "/login/",
            {"username": "tester", "password": "clave-segura-123"},
        )
        self.assertEqual(respuesta_login.status_code, 302)
        cookie = respuesta_login.cookies[settings.SESSION_COOKIE_NAME]
        self.assertEqual(int(cookie["max-age"]), settings.SESSION_COOKIE_AGE)
        self.assertFalse(settings.SESSION_EXPIRE_AT_BROWSER_CLOSE)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_logout_web_cierra_sesion(self):
        self.client.login(username="tester", password="clave-segura-123")

        respuesta = self.client.post("/logout/")

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/login/", respuesta.url)
        self.assertRedirects(self.client.get("/"), "/login/?next=/")

    def test_decorador_preserva_nombre_de_vista(self):
        from .views import inicio

        self.assertEqual(inicio.__name__, "inicio")

    def test_swagger_ui_y_esquema_openapi_son_publicos(self):
        respuesta_docs = self.client.get("/api/docs/")
        respuesta_schema = self.client.get("/api/schema/")

        self.assertEqual(respuesta_docs.status_code, 200)
        self.assertContains(respuesta_docs, "swagger-ui-bundle.js")
        self.assertEqual(respuesta_schema.status_code, 200)
        self.assertEqual(respuesta_schema["Content-Type"], "application/yaml")
        self.assertTrue(respuesta_schema.content.startswith(b"openapi: 3.0.3"))


class PruebasAutenticacionApi(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.usuario = User.objects.create_user(
            username="tester",
            password="clave-segura-123",
        )

    def obtener_tokens(self):
        respuesta = self.api.post(
            "/api/token/",
            {"username": "tester", "password": "clave-segura-123"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.data

    def test_login_jwt_correcto_asocia_sesion_al_usuario(self):
        tokens = self.obtener_tokens()

        self.assertIn("access", tokens)
        self.assertIn("refresh", tokens)
        self.assertTrue(ApiSession.objects.filter(user=self.usuario).exists())

    def test_login_incorrecto_devuelve_no_autorizado(self):
        respuesta = self.api.post(
            "/api/token/",
            {"username": "tester", "password": "mala-clave"},
            format="json",
        )

        self.assertEqual(respuesta.status_code, 401)

    def test_refresh_emite_access_valido(self):
        tokens = self.obtener_tokens()

        respuesta = self.api.post(
            "/api/token/refresh/",
            {"refresh": tokens["refresh"]},
            format="json",
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("access", respuesta.data)
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {respuesta.data['access']}")
        self.assertEqual(self.api.get("/planes/api/planes/").status_code, 200)

    def test_refresh_invalido_devuelve_no_autorizado(self):
        respuesta = self.api.post(
            "/api/token/refresh/",
            {"refresh": "no-es-un-jwt"},
            format="json",
        )

        self.assertEqual(respuesta.status_code, 401)

    def test_api_exige_bearer_y_rechaza_token_invalido_o_vencido(self):
        self.assertEqual(self.api.get("/planes/api/planes/").status_code, 401)

        tokens = self.obtener_tokens()
        self.api.credentials(HTTP_AUTHORIZATION="Bearer no-es-un-jwt")
        self.assertEqual(self.api.get("/planes/api/planes/").status_code, 401)

        expired_access = AccessToken(tokens["access"])
        expired_access.set_exp(
            from_time=timezone.now() - timedelta(minutes=10),
            lifetime=timedelta(seconds=1),
        )
        self.api.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(expired_access)}"
        )
        self.assertEqual(self.api.get("/planes/api/planes/").status_code, 401)

    def test_sesion_web_no_autentica_api(self):
        self.api.force_login(self.usuario)

        respuesta = self.api.get("/planes/api/planes/")

        self.assertEqual(respuesta.status_code, 401)

    def test_logout_revoca_refresh_y_access_de_inmediato(self):
        tokens = self.obtener_tokens()
        access = tokens["access"]
        session = ApiSession.objects.get(user=self.usuario)

        respuesta = self.api.post(
            "/api/logout/",
            {"refresh": tokens["refresh"]},
            format="json",
        )

        self.assertEqual(respuesta.status_code, 200)
        session.refresh_from_db()
        self.assertIsNotNone(session.revoked_at)
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(self.api.get("/planes/api/planes/").status_code, 401)
        self.assertEqual(
            self.api.post(
                "/api/token/refresh/",
                {"refresh": tokens["refresh"]},
                format="json",
            ).status_code,
            401,
        )

    def test_logout_requiere_refresh(self):
        respuesta = self.api.post("/api/logout/", {}, format="json")

        self.assertEqual(respuesta.status_code, 400)
