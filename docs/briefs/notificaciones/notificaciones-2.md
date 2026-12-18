# Brief notificaciones-2: API

- Spec: docs/specs/notificaciones.md
- Contrato: docs/briefs/notificaciones/contrato.md
- Worktree: worktrees/notificaciones-2/   Rama: feat/notificaciones-2-api
- Depende de: nada   En paralelo con: notificaciones-1

## Objetivo

Exponer destinatarios y grupos en `/api/v1/notificaciones/`, con los permisos de la spec. Las pruebas de esta zona viven en `notificaciones/pruebas_api.py`. El brief 1 las engancha desde `notificaciones/tests.py` al integrar.

## Archivos que puede tocar

- `notificaciones/serializers.py`
- `notificaciones/views.py`
- `notificaciones/urls.py`
- `notificaciones/pruebas_api.py`
- `template_django_standalone/urls.py`

## Decisiones fijadas

- Las del contrato: rutas, nombres de vistas, serializers y URLs, forma de los objetos, `grupos` como lista de nombres, paginación heredada, `filter_backends = []`, permisos y códigos HTTP.
- `DestinatarioRetrieveUpdateView` y `GrupoRetrieveUpdateView` no implementan `DELETE`.
- El include de `notificaciones.urls` va dentro del `if settings.USE_DRF` que ya está en `template_django_standalone/urls.py`.
- Clases de prueba con prefijo `TestApi`, definidas en `notificaciones.pruebas_api` (ese `__module__` es el que el cargador copia). Usuario de 403 y de 201: no superuser. 401: cliente sin credenciales. 201 y 200: `APIClient.force_authenticate` y el permiso del método (`add_`, `change_`, `view_` de `destinatario` o `grupo`).
- Pruebas: POST con nombre, correo válido y grupos existentes responde 201 y queda la asociación; correo vacío o inválido responde 400 y no guarda; un nombre de grupo que no existe responde 400, el mensaje lo contiene, y no guarda (tampoco un PATCH que traía otros campos); PUT y PATCH de destinatario y de grupo responden 200; un PATCH de destinatario sin la clave `grupos` deja la asociación igual; un PATCH con `grupos` reemplaza la lista; sin token, 401; autenticado sin permiso, 403; `DELETE` a un detalle, 405; no resuelven `/api/v1/notificaciones/plantillas/` ni `/api/v1/notificaciones/envios/`; con `USE_DRF` en false, `/api/v1/notificaciones/destinatarios/` no resuelve.
- Para el caso `USE_DRF=false`, la URLconf ya se armó al importar. Recarga `template_django_standalone.urls` con `override_settings(USE_DRF=False)`, `django.urls.clear_url_caches` e `importlib.reload`. Al terminar la prueba, vuelve a cargar las urls con `USE_DRF` en true para no contaminar el resto.

## Lo que no

- No crees `notificaciones/__init__.py`, `apps.py`, modelos, admin, migración, `notificar.py` ni `notificaciones/tests.py`.
- No toques `settings/`. El app en `INSTALLED_APPS` y el correo son del brief 1.
- No agregues filtros, búsqueda, `ordering` en la vista, baja por API, canal, ni rutas de plantillas o envíos.
- No cambies `users` ni los grupos de `post_migrate`.
- No renombres `pruebas_api.py` a `test_*.py` ni a `tests.py`.

## Cuándo detenerse y reportar

- Una decisión que no está aquí, en el contrato ni en la spec.
- Si `pytest notificaciones/pruebas_api.py` falla solo porque en este worktree no está `notificaciones.models` o el app no está en `INSTALLED_APPS`, no copies esos archivos y no edites settings. Repórtalo como pendiente de integración. Cualquier otro fallo se arregla aquí.

## Qué entregar

- Commits en la rama, sin `git push`.
- `poetry run pytest notificaciones/pruebas_api.py --rootdir=. -c pyproject.toml`, con el resultado de arriba.
- Black e isort en los archivos tocados.
- El informe del builder: archivos, qué corriste y con qué resultado, y qué decidiste sin que el brief lo dijera.
