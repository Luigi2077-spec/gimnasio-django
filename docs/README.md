# Documentación de la API

## Archivos

- `openapi.yaml`: contrato OpenAPI 3.0.3 para autenticación, planes y socios.
- `Gimnasio-Django.postman_collection.json`: colección Postman 2.1 lista para importar.
- `INTEGRACION_AUTENTICACION.md`: diferencias detectadas y coordinación necesaria con Luis.

## Swagger UI

Con el servidor Django en ejecución, abre `http://localhost:8000/api/docs/` para explorar y probar la API desde Swagger UI. La interfaz carga el contrato OpenAPI publicado en `http://localhost:8000/api/schema/`.

## Importar en Postman

1. Importa `Gimnasio-Django.postman_collection.json`.
2. Configura las variables de colección `baseUrl`, `username` y `password`.
3. Ejecuta primero **Autenticación → Obtener tokens**.
4. Ejecuta los CRUD de Planes y Socios. La colección utiliza automáticamente `accessToken`.
5. Para renovar, ejecuta **Renovar access**. Para cerrar sesión, ejecuta **Cerrar sesión / revocar refresh**.

Usa credenciales de desarrollo propias en Postman. No guardes tokens ni contraseñas reales en Git.

## Reglas de datos

### Plan
- `nombre`: obligatorio, máximo 100 caracteres.
- `precio`: decimal no negativo.
- `duracion_dias`: entero mayor que cero.
- `descripcion`: opcional.
- `activo`: booleano.

### Socio
- `nombre`, `apellido`, `rut`, `correo` y `telefono`: obligatorios.
- `rut`: RUT chileno válido; se normaliza como `12345678-5` y debe ser único.
- `telefono`: formato `+569XXXXXXXX`.
- `correo`: dirección de correo válida.
- `plan`: ID de un plan activo o `null`.
- `fecha_inscripcion`: generada por el servidor y de solo lectura.

## Respuestas HTTP

- `200`: consulta o actualización correcta.
- `201`: creación correcta.
- `204`: eliminación correcta, sin cuerpo.
- `400`: validación o solicitud incorrecta.
- `401`: falta autenticación o credenciales inválidas.
- `404`: recurso inexistente.
