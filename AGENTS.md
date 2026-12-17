# AGENTS.md — template_django_standalone

Reglas de este repositorio. El cómo está en `README.md` y `docs/`. Es un proyecto único: Poetry instala desde este `pyproject.toml`. No hay Pants ni Poetry Monoranger.

## Layout

- Directorio en `snake_case` = paquete interno = módulo de `DJANGO_SETTINGS_MODULE`. En `pyproject.toml`, `name` en kebab-case.
- `manage.py` en la raíz. Apps (`users`, `production`) al mismo nivel que el paquete del proyecto.

## Dependencias

- Las librerías viven en este `pyproject.toml`. Una nueva entra con `poetry add` y queda en `poetry.lock`.
- El `Dockerfile` instala con `poetry install --no-root` y `POETRY_VIRTUALENVS_CREATE=false`.

## Settings

- `settings/__init__.py` carga `.env` y después lee `DJANGO_ENV` (`local` | `development` | `production`). Otro valor cae en `local`.
- `local.py`, `development.py` y `production.py` importan `base.py` y pisan lo que cambia.
- `local`: SQLite. `development` y `production`: Postgres (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_SCHEMA` default `public`).
- `production`: `SECRET_KEY` obligatoria. Hosts y CORS solo desde el entorno.
- `USE_DRF` default `true`. En `false` no se monta `/api/v1/` ni las apps de DRF, simplejwt, drf-yasg y django-filter.
- El `Dockerfile` de desarrollo usa `runserver`. Esta plantilla no usa Channels, Daphne, Redis ni GCS.

## Auth y permisos

- `AUTH_USER_MODEL = users.User`. Login por `email`.
- Con DRF, el permiso de default es `IsAuthenticated`. Vistas de datos: `IsAuthenticated` + `DjangoModelPermissions`.
- `GET /` y `POST /api/v1/token/` (y refresh) son públicos.
- Los grupos Administrador General, Operador, Auditor y cliente se arman en `post_migrate` con `permissions.set()`. Un cambio manual en esos cuatro nombres se pierde en el próximo `migrate`.
- Permisos custom (`download_`, `import_`, `validate_`) se declaran en `Meta.permissions` del modelo. El grupo los toma en el `migrate` siguiente si el prefijo coincide.

## Modelos, auditlog y filtros

- Modelo nuevo que deba historiarse: `auditlog.register` en su `models.py`, con `__str__` que no dependa de `get_full_name` (este `User` no lo tiene). Secretos en `mask_fields`.
- El middleware de auditlog va después de `AuthenticationMiddleware`.
- Listado filtrable: `FilterSet` + `filterset_class`. `DjangoFilterBackend`, `SearchFilter` y `OrderingFilter` ya están en `REST_FRAMEWORK`.
- Si `get_queryset` define `order_by`, no pongas `ordering` en la vista: `OrderingFilter` lo reemplaza.

## Tests y formato

- Black line-length 100, isort profile black.
- `poetry run pytest users/tests.py --rootdir=. -c pyproject.toml`.
- Tests con `DJANGO_ENV=local` (SQLite).

## Docker

- Imagen `python:3.12-slim-bookworm`, Poetry 2.1.3.
- Arranque: `migrate --noinput` y `runserver 0.0.0.0:8000`.
- Al renombrar el paquete, actualiza `DJANGO_SETTINGS_MODULE` en el `Dockerfile`.

## Trabajar con agentes

Flujo (taller, sesión 3): spec -> contrato y briefs -> builder -> revisor -> integrar.

1. `.agents/skills/spec-repo` -> `docs/specs/<tarea>.md` (entrevista, pocas preguntas).
2. `.agents/skills/repartir` -> `docs/briefs/<tarea>/contrato.md` (con su mapa) y un brief por tarea.
3. **builder** (`.agents/agents/builder.md`): implementa un brief en su worktree.
4. **revisor** (`.agents/agents/revisor.md`): revisa la rama contra el brief y el contrato -> APRUEBO / RECHAZO.
5. Se integra lo aprobado y corre `pytest`.

La spec, el contrato y los briefs se commitean. Hay un ejemplo completo en `docs/specs/eventos-produccion.md`
y `docs/briefs/eventos-produccion/`.

**Verificar** (lo que el builder y el revisor corren): ver «Tests y formato» más arriba
(`poetry run pytest ... ` + Black/isort).

Los roles viven en `.agents/agents/`. Antigravity los lee directo; OpenCode por `.opencode/agents/`.
