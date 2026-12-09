from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from planes.models import Plan
from .models import Socio


class PruebasApiSocios(TestCase):

    def setUp(self):
        self.usuario = User.objects.create_user(
            username='tester_socios',
            password='clave-segura-123',
        )
        self.api = APIClient()
        self.api.force_authenticate(user=self.usuario)
        self.plan = Plan.objects.create(
            nombre='Plan Mensual',
            precio='20000.00',
            duracion_dias=30,
            activo=True,
        )
        self.socio = Socio.objects.create(
            nombre='Ana',
            apellido='Pérez',
            rut='11111111-1',
            correo='ana@example.com',
            telefono='+56912345678',
            plan=self.plan,
        )
        self.url_lista = '/socios/api/socios/'

    def datos_socio(self, **cambios):
        datos = {
            'nombre': 'Carlos',
            'apellido': 'González',
            'rut': '22222222-2',
            'correo': 'carlos@example.com',
            'telefono': '+56987654321',
            'plan': self.plan.pk,
            'activo': True,
        }
        datos.update(cambios)
        return datos

    def test_listar_socios(self):
        respuesta = self.api.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.data), 1)

    def test_crear_socio(self):
        respuesta = self.api.post(
            self.url_lista,
            self.datos_socio(),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(Socio.objects.count(), 2)
        self.assertEqual(respuesta.data['rut'], '22222222-2')

    def test_rechaza_rut_invalido(self):
        respuesta = self.api.post(
            self.url_lista,
            self.datos_socio(rut='12345678-0'),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('rut', respuesta.data)

    def test_rechaza_telefono_invalido(self):
        respuesta = self.api.post(
            self.url_lista,
            self.datos_socio(telefono='912345678'),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('telefono', respuesta.data)

    def test_rechaza_correo_invalido(self):
        respuesta = self.api.post(
            self.url_lista,
            self.datos_socio(correo='correo-no-valido'),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('correo', respuesta.data)

    def test_rechaza_rut_duplicado(self):
        respuesta = self.api.post(
            self.url_lista,
            self.datos_socio(rut='11.111.111-1'),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('rut', respuesta.data)

    def test_rechaza_plan_inactivo(self):
        plan_inactivo = Plan.objects.create(
            nombre='Plan antiguo',
            precio='10000.00',
            duracion_dias=30,
            activo=False,
        )
        respuesta = self.api.post(
            self.url_lista,
            self.datos_socio(plan=plan_inactivo.pk),
            format='json',
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('plan', respuesta.data)

    def test_obtener_socio_existente(self):
        respuesta = self.api.get(f'/socios/api/socios/{self.socio.pk}/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.data['rut'], '11111111-1')

    def test_actualizar_socio(self):
        datos = {
            'nombre': 'Ana María',
            'apellido': 'Pérez',
            'rut': '11111111-1',
            'correo': 'ana.maria@example.com',
            'telefono': '+56912345678',
            'plan': self.plan.pk,
            'activo': True,
        }
        respuesta = self.api.put(
            f'/socios/api/socios/{self.socio.pk}/',
            datos,
            format='json',
        )
        self.assertEqual(respuesta.status_code, 200)
        self.socio.refresh_from_db()
        self.assertEqual(self.socio.nombre, 'Ana María')

    def test_eliminar_socio(self):
        respuesta = self.api.delete(
            f'/socios/api/socios/{self.socio.pk}/'
        )
        self.assertEqual(respuesta.status_code, 204)
        self.assertFalse(Socio.objects.filter(pk=self.socio.pk).exists())

    def test_socio_inexistente_devuelve_404(self):
        respuesta = self.api.get('/socios/api/socios/999999/')
        self.assertEqual(respuesta.status_code, 404)

    def test_api_requiere_autenticacion(self):
        cliente_anonimo = APIClient()
        respuesta = cliente_anonimo.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 401)
