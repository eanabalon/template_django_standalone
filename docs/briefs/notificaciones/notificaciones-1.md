# Brief notificaciones-1: dominio y envío

- Spec: docs/specs/notificaciones.md
- Contrato: docs/briefs/notificaciones/contrato.md
- Worktree: worktrees/notificaciones-1/   Rama: feat/notificaciones-1-dominio
- Depende de: nada   En paralelo con: notificaciones-2

## Objetivo

Dejar la app `notificaciones` con sus cuatro modelos, el admin, la migración, el correo en memoria y `notificar(grupo, plantilla, contexto)`. Las pruebas de esta zona viven en `notificaciones/tests.py` y cubren los criterios de la spec que no son la API.

## Archivos que puede tocar

- `notificaciones/__init__.py` (vacío)
- `notificaciones/apps.py`
- `notificaciones/models.py`
- `notificaciones/admin.py`
- `notificaciones/notificar.py`
- `notificaciones/migrations/__init__.py`
- `notificaciones/migrations/0001_initial.py` (la que genere `makemigrations`)
- `notificaciones/tests.py`
- `template_django_standalone/settings/base.py`

## Decisiones fijadas

- Las del contrato. No las reinterpretes: modelos, `on_delete`, `related_name`, textos de `NotificacionError`, orden de `notificar` y el bloque `_cargar_pruebas` al final de `tests.py`.
- Admin: los cuatro modelos registrados. `DestinatarioAdmin` muestra `id`, `nombre`, `correo`, `activo` y deja editar `grupos`. `GrupoAdmin`: `id`, `nombre`. `PlantillaAdmin`: `id`, `nombre`, `asunto`, y el formulario guarda `nombre`, `asunto`, `cuerpo`. `EnvioAdmin`: `id`, `grupo`, `plantilla`, `destinatario`, `correo`, `resultado`, `momento`; campos de solo lectura y `has_add_permission` en false. El borrado de un envío queda el de Django.
- La migración sale de `makemigrations notificaciones`. Una sola, la inicial.
- Pruebas con prefijo `TestModelo` o `TestEnvio`, en `notificaciones/tests.py`, por encima del cargador. Tienen que cubrir: alta de dos destinatarios con el mismo correo; `nombre` de grupo y de plantilla únicos; auditlog al crear y al editar destinatario, grupo y plantilla, incluido un cambio que solo toca `grupos`; `Envio` sin auditlog; `EMAIL_BACKEND` y `DEFAULT_FROM_EMAIL` bajo `DJANGO_ENV=local`; los cuatro modelos en el admin; `notificar` con el contexto de la spec (`Aviso {planta}` / `Estado {estado}`, `origen` sobra) a cada activo del grupo, con fila `enviado` y correo en el outbox; un destinatario en dos grupos solo recibe el grupo pedido; un inactivo no sale; grupo sin activos devuelve las dos listas vacías y no guarda filas; grupo inexistente, plantilla inexistente, clave faltante y texto que no se puede formatear lanzan `NotificacionError` sin outbox y sin filas; un `send_mail` que lanza sigue con el resto, llena `fallidos` con el correo y `str(exc)`, guarda `fallido` y no lanza.
- Para el fallo de transporte, parchea `notificaciones.notificar.send_mail`.
- No importes `settings/production.py` en las pruebas.

## Lo que no

- No crees serializers, vistas, `notificaciones/urls.py`, `notificaciones/pruebas_api.py` ni toques `template_django_standalone/urls.py`.
- No toques `users`, los cuatro grupos de `post_migrate`, ni `local.py` / `development.py` / `production.py`.
- No agregues canal, SMTP, cola, dependencia ni variable de entorno.
- No registres `Envio` en auditlog y no expongas plantillas ni envíos en la API.
- No borres el cargador de `pruebas_api` ni le cambies el nombre del módulo.

## Cuándo detenerse y reportar

- Una decisión que no está aquí, en el contrato ni en la spec.
- `makemigrations` quiere más de una migración, o pide tocar una migración de `users`.

## Qué entregar

- Commits en la rama, sin `git push`.
- `poetry run pytest notificaciones/tests.py --rootdir=. -c pyproject.toml` en verde (en este worktree `pruebas_api` no está: el cargador lo salta).
- Black e isort en los archivos tocados.
- El informe del builder: archivos, qué corriste y con qué resultado, y qué decidiste sin que el brief lo dijera.
