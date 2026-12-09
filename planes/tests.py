from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Plan


class PruebasApiPlanes(TestCase):

    def setUp(self):
        self.usuario = User.objects.create_user(
            username='tester_planes',
            password='clave-segura-123',
        )
        self.api = APIClient()
        self.api.force_authenticate(user=self.usuario)
        self.plan = Plan.objects.create(
            nombre='Plan Mensual',
            descripcion='Acceso por un mes',
            precio='20000.00',
            duracion_dias=30,
            activo=True,
        )
        self.url_lista = '/planes/api/planes/'

    def test_listar_planes(self):
        respuesta = self.api.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.data), 1)

    def test_crear_plan(self):
        datos = {
            'nombre': 'Plan Anual',
            'descripcion': 'Acceso por un año',
            'precio': '150000.00',
            'duracion_dias': 365,
            'activo': True,
        }
        respuesta = self.api.post(self.url_lista, datos, format='json')
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(Plan.objects.count(), 2)

    def test_rechaza_precio_negativo(self):
        datos = {
            'nombre': 'Plan inválido',
            'precio': '-100.00',
            'duracion_dias': 30,
            'activo': True,
        }
        respuesta = self.api.post(self.url_lista, datos, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('precio', respuesta.data)

    def test_rechaza_duracion_cero(self):
        datos = {
            'nombre': 'Plan inválido',
            'precio': '100.00',
            'duracion_dias': 0,
            'activo': True,
        }
        respuesta = self.api.post(self.url_lista, datos, format='json')
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('duracion_dias', respuesta.data)

    def test_obtener_plan_existente(self):
        respuesta = self.api.get(f'/planes/api/planes/{self.plan.pk}/')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.data['nombre'], 'Plan Mensual')

    def test_actualizar_plan(self):
        datos = {
            'nombre': 'Plan Mensual Actualizado',
            'descripcion': 'Nueva descripción',
            'precio': '25000.00',
            'duracion_dias': 30,
            'activo': True,
        }
        respuesta = self.api.put(
            f'/planes/api/planes/{self.plan.pk}/',
            datos,
            format='json',
        )
        self.assertEqual(respuesta.status_code, 200)
        self.plan.refresh_from_db()
        self.assertEqual(self.plan.nombre, 'Plan Mensual Actualizado')

    def test_eliminar_plan(self):
        respuesta = self.api.delete(f'/planes/api/planes/{self.plan.pk}/')
        self.assertEqual(respuesta.status_code, 204)
        self.assertFalse(Plan.objects.filter(pk=self.plan.pk).exists())

    def test_plan_inexistente_devuelve_404(self):
        respuesta = self.api.get('/planes/api/planes/999999/')
        self.assertEqual(respuesta.status_code, 404)

    def test_api_requiere_autenticacion(self):
        cliente_anonimo = APIClient()
        respuesta = cliente_anonimo.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 401)
