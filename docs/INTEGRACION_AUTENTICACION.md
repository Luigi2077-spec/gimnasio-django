# Integración de autenticación: dependencia con Luis

## Contrato acordado

La documentación de esta rama describe el siguiente contrato:

- `POST /api/token/`: recibe `username` y `password`; responde `access` y `refresh`.
- `POST /api/token/refresh/`: recibe `refresh`; responde un nuevo `access`.
- `POST /api/logout/`: recibe `refresh` para revocar el token/sesión.
- Los CRUD protegidos usan `Authorization: Bearer <access>`.
- Las páginas HTML mantienen el login Django y su cookie de sesión; no se mezclan con Bearer.

## Estado observado en main al iniciar esta rama

En el commit base `14d5921416a25df71f2462320b592a9c865bab35` se observó una implementación anterior/diferente:

- `gimnasio_project/settings.py` usa `rest_framework.authentication.TokenAuthentication` y `IsAuthenticated` global.
- `gimnasio_project/urls.py` publica `/api/login/` y `/api/logout/`; no publica `/api/token/` ni `/api/token/refresh/`.
- `gimnasio_project/auth_views.py` devuelve un campo `token` (no `access` y `refresh`) y el logout elimina el token asociado a la autenticación de la petición.
- No se encontró rotación JWT ni endpoint de refresh en esos archivos.

## Acción requerida para integrar

Luis debe implementar el contrato JWT en los archivos centrales que están fuera del alcance de esta rama. No se modificaron `settings.py`, `urls.py`, `auth_views.py` ni `gimnasio_project/tests.py`.

Después de integrar los cambios de Luis:

1. Confirmar que SimpleJWT (u otra solución JWT acordada) está instalado y configurado.
2. Confirmar que las tres rutas y los nombres de campos coinciden exactamente con el contrato.
3. Confirmar que las vistas CRUD aceptan el esquema Bearer. Las vistas de esta rama declaran explícitamente `IsAuthenticated` y heredan la clase de autenticación configurada centralmente.
4. Ejecutar las pruebas de integración con un JWT real y verificar que las páginas HTML siguen usando sesión Django.
5. Actualizar esta documentación y la colección si Luis comunica cambios en el contrato.

## Alcance de las pruebas de esta rama

Las pruebas de planes y socios usan `force_authenticate` para probar la lógica CRUD independientemente del mecanismo de autenticación. También comprueban que un cliente anónimo recibe `401`. La validación del encabezado Bearer JWT real queda pendiente de la integración de autenticación de Luis.
